# Nonogram solver — make.fun

Entry for **nonogram-solver-01-run-20261202** (total prize $150, 50 winning
slots). Submitted 2026-12-02, passed all checks.

- Submission ID: `01a2377a-7f9d-769c-b205-aa2bc016f8c4`
- Local score: **600,000** (puzzles i001–i006 fully solved, i007–i010 unsolved),
  ~17 seconds, well above the official `line-guess` baseline (200,000).
- Result due: 2026-12-25 20:10 (Beijing time).

## How it works

Node.js (TypeScript) program that solves 10 nonogram puzzles within 60 seconds:

- exact line solving (forward/backward DP over block placements) propagated
  to a fixed point,
- limited probing at the root to correct contradictions,
- depth-first search over single-cell branches with incremental propagation.

Deterministic by construction: the search is cut off by counted work
(line solves), never by the wall clock, so two runs write the same bytes.

## Files

- `main.ts` — the solver (submitted version).
- `LICENSE` — MIT.
