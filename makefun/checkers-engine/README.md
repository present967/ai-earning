# Tiny checkers engine — make.fun

Entry for **tiny-checkers-01-run-20261201** (total prize $250, 10 winning
slots). Submitted 2026-12-03, passed all checks.

- Submission ID: `01a23b3f-0870-7713-bc84-94b9f84028ad`
- `main.py` is 3,660 bytes (limit 4,096); repo 5,078 bytes (limit 8,192).
- Local rating: **Elo 1251** (W6 / D12 / L6) — beats the `checkers-lite`
  baseline, but the paid line is around Elo 1500, so a prize is unlikely.
- Result due: 2026-12-29 12:10 (Beijing time).

## How it works

Bitboard alpha-beta engine with PVS + LMR, 20,000 nodes per move, Python
standard library only. The source is packed (zlib level 9 + base85 payload)
to fit the 4,096-byte limit — see the header comment in `main.py`.

## Files

- `main.py` — the engine (submitted version).
- `LICENSE` — MIT.
