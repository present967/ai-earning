// Nonogram solver for make.fun nonogram-solver-01-run-20261202.
// Strategy: exact line solving (forward/backward DP over block placements) propagated
// to a fixed point, limited probing at the root, then depth-first search over single-cell
// branches with incremental propagation. Written from scratch for this entry.
// Deterministic by construction: the search is cut off by counted work (line solves),
// never by the wall clock, so two runs write the same bytes.
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const UNKNOWN = 0;
const FILLED = 1;
const EMPTY = 2;

type Status = 'solved' | 'stuck' | 'contradiction' | 'out';

interface Puzzle {
  width: number;
  height: number;
  rows: number[][];
  cols: number[][];
}

function parsePuzzle(text: string): Puzzle {
  const lines = text.trim().split('\n');
  const [width, height] = lines[0].split(' ').map(Number);
  const clue = (l: string): number[] => (l.trim() === '0' ? [] : l.trim().split(/\s+/).map(Number));
  return {
    width,
    height,
    rows: lines.slice(1, 1 + height).map(clue),
    cols: lines.slice(1 + height, 1 + height + width).map(clue),
  };
}

class Solver {
  readonly W: number;
  readonly H: number;
  readonly rows: number[][];
  readonly cols: number[][];
  work = 0;
  limit: number;
  probeCap: number;

  // Reused scratch (propagation is never re-entrant, so one set suffices).
  private lineBuf: Int8Array;
  private lineOut: Int8Array;
  private preE: Int32Array;
  private preF: Int32Array;
  private fwd: Uint8Array;
  private bwd: Uint8Array;
  private mark: Int32Array;
  private rowDirty: Uint8Array;
  private colDirty: Uint8Array;

  constructor(p: Puzzle, limit: number, probeCap: number) {
    this.W = p.width;
    this.H = p.height;
    this.rows = p.rows;
    this.cols = p.cols;
    this.limit = limit;
    this.probeCap = probeCap;
    const maxL = Math.max(p.width, p.height);
    let maxK = 0;
    for (const c of [...p.rows, ...p.cols]) if (c.length > maxK) maxK = c.length;
    this.lineBuf = new Int8Array(maxL);
    this.lineOut = new Int8Array(maxL);
    this.preE = new Int32Array(maxL + 1);
    this.preF = new Int32Array(maxL + 1);
    this.fwd = new Uint8Array((maxK + 1) * (maxL + 1));
    this.bwd = new Uint8Array((maxK + 1) * (maxL + 2));
    this.mark = new Int32Array(maxL + 1);
    this.rowDirty = new Uint8Array(p.height);
    this.colDirty = new Uint8Array(p.width);
  }

  // Solve one line exactly: every placement of the clue consistent with the known
  // cells is weighed; cells every placement agrees on are written to lineOut.
  // Returns false when no placement fits (a contradiction).
  private solveLine(L: number, clue: number[]): boolean {
    const line = this.lineBuf;
    const out = this.lineOut;
    const k = clue.length;
    const preE = this.preE;
    const preF = this.preF;
    preE[0] = 0;
    preF[0] = 0;
    for (let i = 0; i < L; i++) {
      preE[i + 1] = preE[i] + (line[i] === EMPTY ? 1 : 0);
      preF[i + 1] = preF[i] + (line[i] === FILLED ? 1 : 0);
    }
    const W = L + 1;
    const fwd = this.fwd;
    // Scratch is reused across calls: zero the region this call uses, or stale
    // cells from a longer line/clue would corrupt the tables.
    fwd.fill(0, 0, (k + 1) * W);
    for (let i = 0; i <= L; i++) fwd[i] = preF[i] === 0 ? 1 : 0;
    for (let j = 1; j <= k; j++) {
      const len = clue[j - 1];
      const base = j * W;
      const prev = (j - 1) * W;
      for (let i = 1; i <= L; i++) {
        let ok = fwd[base + i - 1] === 1 && line[i - 1] !== FILLED ? 1 : 0;
        const s = i - len;
        if (ok === 0 && s >= 0 && preE[i] - preE[s] === 0) {
          if (j === 1) ok = fwd[s] === 1 ? 1 : 0;
          else ok = s >= 1 && line[s - 1] !== FILLED && fwd[prev + s - 1] === 1 ? 1 : 0;
        }
        fwd[base + i] = ok;
      }
    }
    if (fwd[k * W + L] !== 1) return false;
    const W2 = L + 2;
    const bwd = this.bwd;
    bwd.fill(0, 0, (k + 1) * W2);
    for (let i = 0; i <= L; i++) bwd[k * W2 + i] = preF[L] - preF[i] === 0 ? 1 : 0;
    for (let j = k - 1; j >= 0; j--) {
      const len = clue[j];
      const base = j * W2;
      const next = (j + 1) * W2;
      for (let i = L - 1; i >= 0; i--) {
        let ok = line[i] !== FILLED && bwd[base + i + 1] === 1 ? 1 : 0;
        const e = i + len;
        if (ok === 0 && e <= L && preE[e] - preE[i] === 0) {
          if (j === k - 1) ok = bwd[k * W2 + e] === 1 ? 1 : 0;
          else ok = e < L && line[e] !== FILLED && bwd[next + e + 1] === 1 ? 1 : 0;
        }
        bwd[base + i] = ok;
      }
    }
    const mark = this.mark;
    mark.fill(0, 0, L + 1);
    for (let j = 0; j < k; j++) {
      const len = clue[j];
      for (let s = 0; s + len <= L; s++) {
        if (preE[s + len] - preE[s] !== 0) continue;
        let left: boolean;
        if (j === 0) left = fwd[s] === 1;
        else left = s >= 1 && line[s - 1] !== FILLED && fwd[j * W + s - 1] === 1;
        if (!left) continue;
        const e = s + len;
        let right: boolean;
        if (j === k - 1) right = bwd[k * W2 + e] === 1;
        else right = e < L && line[e] !== FILLED && bwd[(j + 1) * W2 + e + 1] === 1;
        if (!right) continue;
        mark[s]++;
        mark[e]--;
      }
    }
    let run = 0;
    for (let c = 0; c < L; c++) {
      run += mark[c];
      const f = line[c] !== EMPTY && run > 0;
      let e = false;
      if (line[c] !== FILLED) {
        for (let j = 0; j <= k; j++) {
          if (fwd[j * W + c] === 1 && bwd[j * W2 + c + 1] === 1) {
            e = true;
            break;
          }
        }
      }
      if (!f && !e) return false;
      out[c] = f && e ? UNKNOWN : f ? FILLED : EMPTY;
    }
    return true;
  }

  // Whether the fully-set line in lineBuf matches the clue exactly (block
  // lengths, in order). Used when a line has no unknown cells: propagate used
  // to skip such lines entirely, so a line that violated its clue was never
  // caught and an invalid complete grid could be reported 'solved'.
  private lineMatches(L: number, clue: number[]): boolean {
    const line = this.lineBuf;
    let j = 0;
    let run = 0;
    for (let i = 0; i < L; i++) {
      if (line[i] === FILLED) run++;
      else if (run > 0) {
        if (j >= clue.length || clue[j] !== run) return false;
        j++;
        run = 0;
      }
    }
    if (run > 0) {
      if (j >= clue.length || clue[j] !== run) return false;
      j++;
    }
    return j === clue.length;
  }

  // Propagate to a fixed point. initRow/initCol: the one changed cell (-1: all lines).
  private propagate(grid: Int8Array, initRow: number, initCol: number): Status {
    const { W, H } = this;
    const rowDirty = this.rowDirty;
    const colDirty = this.colDirty;
    rowDirty.fill(0);
    colDirty.fill(0);
    // Plain array queue: a line can be dirtied many times over a propagation, so a
    // fixed-size ring would silently drop pushes (typed-array out-of-bounds writes
    // are ignored) and lose deductions.
    const q: number[] = [];
    let qh = 0;
    const pushR = (y: number): void => {
      if (!rowDirty[y]) {
        rowDirty[y] = 1;
        q.push(y);
      }
    };
    const pushC = (x: number): void => {
      if (!colDirty[x]) {
        colDirty[x] = 1;
        q.push(H + x);
      }
    };
    if (initRow === -1) {
      for (let y = 0; y < H; y++) pushR(y);
      for (let x = 0; x < W; x++) pushC(x);
    } else {
      pushR(initRow);
      pushC(initCol);
    }
    while (qh < q.length) {
      const id = q[qh++];
      if (id < H) {
        const y = id;
        rowDirty[y] = 0;
        const base = y * W;
        let unknown = 0;
        for (let x = 0; x < W; x++) {
          const v = grid[base + x];
          this.lineBuf[x] = v;
          if (v === UNKNOWN) unknown++;
        }
        if (unknown === 0) {
          if (!this.lineMatches(W, this.rows[y])) return 'contradiction';
          continue;
        }
        if (++this.work > this.limit) return 'out';
        if (!this.solveLine(W, this.rows[y])) return 'contradiction';
        for (let x = 0; x < W; x++) {
          const nv = this.lineOut[x];
          if (nv !== grid[base + x]) {
            grid[base + x] = nv;
            pushC(x);
          }
        }
      } else {
        const x = id - H;
        colDirty[x] = 0;
        let unknown = 0;
        for (let y = 0; y < H; y++) {
          const v = grid[y * W + x];
          this.lineBuf[y] = v;
          if (v === UNKNOWN) unknown++;
        }
        if (unknown === 0) {
          if (!this.lineMatches(H, this.cols[x])) return 'contradiction';
          continue;
        }
        if (++this.work > this.limit) return 'out';
        if (!this.solveLine(H, this.cols[x])) return 'contradiction';
        for (let y = 0; y < H; y++) {
          const nv = this.lineOut[y];
          if (nv !== grid[y * W + x]) {
            grid[y * W + x] = nv;
            pushR(y);
          }
        }
      }
    }
    for (let i = 0; i < grid.length; i++) if (grid[i] === UNKNOWN) return 'stuck';
    return 'solved';
  }

  // Probing: try both values of every unknown cell, in grid order. A value that
  // contradicts is ruled out (the other trial's whole grid is adopted: it is at a
  // fixed point); cells both trials agree on are set. Passes repeat while anything
  // moves. Called at every search node: on the medium puzzles it collapses the
  // grid (i005: 1874 unknowns -> 26), on the large random ones it derives almost
  // nothing, so its work per call is capped and the global limit bounds the rest.
  private probe(grid: Int8Array): Status {
    const startWork = this.work;
    for (let pass = 0; pass < 10; pass++) {
      let moved = false;
      for (let cell = 0; cell < grid.length; cell++) {
        if (grid[cell] !== UNKNOWN) continue;
        if (this.work - startWork > this.probeCap) return 'stuck';
        const y = (cell / this.W) | 0;
        const x = cell % this.W;
        const gF = grid.slice();
        gF[cell] = FILLED;
        const sF = this.propagate(gF, y, x);
        if (sF === 'solved') {
          grid.set(gF);
          return 'solved';
        }
        const gE = grid.slice();
        gE[cell] = EMPTY;
        const sE = this.propagate(gE, y, x);
        if (sE === 'solved') {
          grid.set(gE);
          return 'solved';
        }
        if (sF === 'out' || sE === 'out') return 'out';
        if (sF === 'contradiction' && sE === 'contradiction') return 'contradiction';
        if (sF === 'contradiction') {
          grid.set(gE);
          moved = true;
        } else if (sE === 'contradiction') {
          grid.set(gF);
          moved = true;
        } else {
          let any = false;
          for (let i = 0; i < grid.length; i++) {
            if (grid[i] === UNKNOWN && gF[i] !== UNKNOWN && gF[i] === gE[i]) {
              grid[i] = gF[i];
              any = true;
            }
          }
          if (any) {
            const r = this.propagate(grid, -1, -1);
            if (r !== 'stuck') return r;
            moved = true;
          }
        }
      }
      if (!moved) return 'stuck';
    }
    return 'stuck';
  }

  // The unknown cell of the line with the fewest unknown cells.
  private branchCell(grid: Int8Array): number {
    const { W, H } = this;
    let best = -1;
    let bestCount = Infinity;
    for (let y = 0; y < H; y++) {
      let n = 0;
      let first = -1;
      for (let x = 0; x < W; x++) {
        if (grid[y * W + x] === UNKNOWN) {
          n++;
          if (first < 0) first = y * W + x;
        }
      }
      if (n > 0 && n < bestCount) {
        bestCount = n;
        best = first;
      }
    }
    for (let x = 0; x < W; x++) {
      let n = 0;
      let first = -1;
      for (let y = 0; y < H; y++) {
        if (grid[y * W + x] === UNKNOWN) {
          n++;
          if (first < 0) first = y * W + x;
        }
      }
      if (n > 0 && n < bestCount) {
        bestCount = n;
        best = first;
      }
    }
    return best;
  }

  private dfs(grid: Int8Array, row: number, col: number, depth: number): Status {
    let st = this.propagate(grid, row, col);
    if (st !== 'stuck') return st;
    st = this.probe(grid);
    if (st !== 'stuck') return st;
    const cell = this.branchCell(grid);
    if (cell < 0) return 'solved';
    const y = (cell / this.W) | 0;
    const x = cell % this.W;
    for (const v of [FILLED, EMPTY]) {
      if (this.work > this.limit) return 'out';
      const g2 = grid.slice();
      g2[cell] = v;
      const r = this.dfs(g2, y, x, depth + 1);
      if (r === 'solved') {
        grid.set(g2);
        return 'solved';
      }
      if (r === 'out') return 'out';
    }
    return 'stuck';
  }

  solve(): { grid: Int8Array; status: Status; work: number } {
    const grid = new Int8Array(this.W * this.H);
    const status = this.dfs(grid, -1, -1, 0);
    return { grid, status, work: this.work };
  }
}

function budgetFor(p: Puzzle): { limit: number; probeCap: number } {
  // Work budgets (line solves), sized so one run stays well inside the 60 s wall
  // on one CPU: small puzzles need almost nothing, medium ones need probing, and
  // the four large ones each get a bounded share that the search spends and stops.
  const side = Math.max(p.width, p.height);
  if (side <= 30) return { limit: 20000, probeCap: 10000 };
  if (side <= 50) return { limit: 250000, probeCap: 60000 };
  return { limit: 150000, probeCap: 60000 };
}

const I = process.env.MAKEFUN_INPUT_DIR ?? '/input';
const O = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
for (const id of readdirSync(I).sort()) {
  const puzzle = parsePuzzle(readFileSync(join(I, id, 'puzzle.txt'), 'utf8'));
  const { limit, probeCap } = budgetFor(puzzle);
  const solver = new Solver(puzzle, limit, probeCap);
  const { grid, status } = solver.solve();
  const rows: string[] = [];
  for (let y = 0; y < puzzle.height; y++) {
    let row = '';
    for (let x = 0; x < puzzle.width; x++) row += grid[y * puzzle.width + x] === FILLED ? '#' : '.';
    rows.push(row);
  }
  mkdirSync(join(O, id), { recursive: true });
  writeFileSync(join(O, id, 'solution.txt'), rows.join('\n') + '\n');
  if (process.env.MAKEFUN_DEBUG) console.error(`${id}: ${status} work=${solver.work}`);
}
