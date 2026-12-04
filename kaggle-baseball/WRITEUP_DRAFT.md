# Writeup — Baseball Feature Design Hackathon (DRAFT)

> Draft prepared 2026-12-02. Fill in the bracketed items after joining the
> competition on Kaggle (prize split, judging criteria and maximum team size are
> only visible on the logged-in competition page). Submit the writeup with the
> link to the private notebook shared with the host account `oguzozturk1`
> (Can view). Do **not** attach the notebook or `features.csv` — writeups are public.

## What I built

36 features, one value per team per game, computed from the 11 Statcast season
files (2016–2026, ~7.6M pitches) in a Kaggle notebook. The output is
`features.csv`: 51,274 rows (25,637 games × 2 teams), columns `game_pk`, `team`,
and 36 feature columns. Every feature is a **raw aggregate — a count, a total,
a sum or a distance**. There are no percentages, no ratios, no "per X" values,
no normalized or scaled values, and no trained or machine-learned features,
as the competition requires.

The features fall into five groups:

1. **Pitching process (16 features).** What the team's pitchers did: total
   pitches, fastball / breaking-ball / offspeed counts, called strikes,
   swinging strikes, balls in play allowed, pitches outside the zone, corner
   pitches, two-strike pitches, pitches with runners in scoring position,
   first-pitch strikes, and sums of release velocity, spin rate, vertical and
   horizontal break.
2. **Quality of contact (10 features).** What the team's batters did with the
   ball: hard-hit balls (exit velocity ≥ 95 mph), barrels, solid contact,
   sums of exit velocity and hit distance, ground-ball / line-drive /
   fly-ball counts, and sums of bat speed and swing length (2023 onward only).
3. **Plate discipline (3 features).** Chases outside the zone, balls taken,
   total swings.
4. **Staff usage (2 features).** Distinct pitchers used and bullpen pitches.
5. **Rolling form (5 features).** Sums over the team's previous 3 or 7 games
   in the same season only (called strikes, pitches thrown, hard hits, bullpen
   pitches, swinging strikes) — a short-term form and fatigue signal.

## How the features were built

- The notebook follows the official template: section 2's reader adds
  `pitching_team` / `batting_team` from `inning_topbot`, section 4 computes
  `team_features(game_df, team)` for one team in one game, and section 5 loops
  over all 11 seasons and writes `features.csv`. Section 6 (the automatic
  check) is unchanged; the last cell prints `All checks passed`.
- **Leakage.** In-game features describe the *process* inside the game — the
  pitches thrown, the swings, the contact — exactly like the template's own
  example feature (`called_strikes`). They never use the game's result: no runs,
  no `events`, no wOBA / BABIP / ISO values, no run-expectancy or win-expectancy
  changes, no post-play scores. The rolling features use only games played
  *before* the game in question, within the same season, and are plain sums
  (0 when a team has no earlier game that season).
- **The 95% rule.** Every feature has a value in at least 95% of rows. The two
  bat-tracking features (`bat_speed_sum`, `swing_length_sum`) use columns that
  exist only from 2023, so they are listed in `EXEMPT_FEATURES` and return
  missing (not 0) for earlier seasons, as the template instructs.
- **Determinism.** Only the competition data is used. No downloads, no
  hard-coded game IDs, no randomness: re-running the notebook reproduces the
  same `features.csv`.

## Why these features

The design bets on three ideas. First, *process beats outcome*: how a team
pitches and how hard it hits the ball in a game says more about its true
quality than the scoreline of that single game. Second, *volume in raw sums*:
because ratios and averages are not allowed, the features carry information
through totals (total velocity thrown, total exit velocity, total break) rather
than through rates. Third, *recent form matters*: the rolling sums capture a
staff running hot or a bullpen running on empty, using only games already
played.

## AI use disclosure

I used an AI assistant as a **coding assistant** while building this entry:
it helped draft the Python code that computes the features and helped write
this writeup. The feature design itself — which features to build, how each
one is defined, the leakage rules, and the decision to use only raw aggregates
— is my own. I reviewed the code, checked it against the competition's data
dictionary and the template's feature rules, and I take responsibility for the
submission. [If the competition's rules on AI-assisted entries are clarified
after joining, update this section to match them exactly.]

## Notebook

[Paste the link to the private notebook shared with `oguzozturk1` here.]

## Notes / limitations

- Pitch-type buckets assume the standard Statcast codes (FF four-seam; SL/CU/KC/SV
  breaking; CH/FS/FO/ST offspeed). Sinker (SI) and cutter (FC) are counted in
  totals but in no bucket.
- A "swing" is defined by the `description` field
  (`swinging_strike`, `swinging_strike_blocked`, `foul`, `foul_tip`,
  `hit_into_play`, `foul_bunt`, `missed_bunt`).
- Bat-tracking features are only meaningful from 2023 onward; they are empty
  before that by design.
