# ai-earning

Archive of our team's AI-earning work (December 2026): competition entries,
a Kaggle submission, and video scripts. Everything here was built with free
tools only — no paid APIs, no paid subscriptions.

## Contents

- `makefun/` — make.fun competition entries (Node/Python programs).
  - `nonogram-solver/` — Nonogram solver, submitted 2026-12-02.
  - `checkers-engine/` — Tiny checkers engine (≤4,096 bytes), submitted 2026-12-03.
- `kaggle-baseball/` — Kaggle Baseball Feature Design Hackathon entry:
  36 engineered features + design notes + writeup draft. Submitted 2026-12-02.
- `video-scripts/` — Video scripts and prompt playbook.
  - `real-madrid/` — Real Madrid history short, 60-second timeline narration (v2 draft).
  - `yu-ye-bian-li-dian/` — 《雨夜便利店》 manhua short: storyboard + v3 production log.
  - `short-film-prompt-playbook.md` — Short-film / voice prompt playbook
    (shot-brief syntax, camera moves, CosyVoice 3 / Kokoro / Edge-TTS notes).
- `tools/` — Small utilities for the team.
  - `bugbot.py` — Bug-scan + safe auto-fix bot (Claude wrote it 2026-12-05):
    syntax checks, runs existing tests, static scans for common bug patterns
    (None deref, out-of-bounds, div-by-zero, hardcoded secrets, TODOs,
    duplicate code), safe auto-fixes with `.bugbot.bak` backups, Markdown/JSON
    reports. Usage: `python3 bugbot.py <project-dir> -o report.md --fix`.

## Status (as of 2026-12-05)

- Nonogram: submitted, passed all checks, result due 2026-12-25.
- Checkers: submitted, passed all checks, result due 2026-12-29.
- Kaggle baseball: submitted, judging after the 2027-03-05 deadline.
- Videos: sample films in progress; scripts here are the working drafts.

Each project folder has its own README with details.
