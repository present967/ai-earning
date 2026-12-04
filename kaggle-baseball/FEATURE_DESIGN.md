# Feature Design — Baseball Feature Design Hackathon

Competition: [Baseball Feature Design Hackathon](https://www.kaggle.com/competitions/baseball-feature-design-hackathon)
(Community Hackathon, $10,000 cash, deadline 2027-03-05, ~21 teams as of 2026-12-02.)
Prepared 2026-12-02. The entrant (chen) registers on Kaggle himself; this is the entry plan only.

## The rules that shape every feature below (read from the template notebook)

The template notebook's "features.csv in short" section is the binding spec:

- Output: one row per team per game, all 25,637 games → **51,274 rows**. Columns:
  `game_pk`, `team`, then **25–50 features**.
- Column names: lowercase letters, digits, underscores only, ≤ 60 characters, each used once.
- Values: **numbers only**, no infinite values, no column constant across all rows.
- Every feature must have a value in **≥ 95% of rows** and must not be empty for a whole
  season — **except** features using one of the 9 columns that do not exist in every
  season (`arm_angle` from 2020; `bat_speed`, `swing_length`, `attack_angle`,
  `attack_direction`, `swing_path_tilt`, `intercept_ball_minus_batter_pos_x_inches`,
  `intercept_ball_minus_batter_pos_y_inches`, `miss_distance` from 2023). Such features
  must be listed in `EXEMPT_FEATURES` in the notebook.
- **Only raw aggregates: counts, totals, sums, distances and durations. No percentages,
  no ratios, no "per X" values, no normalized or scaled values, and no trained or
  machine-learned features.** This is the single most important constraint: there is no
  "called-strike rate" or "average fastball velocity" in this plan — only counts and
  sums. (A mean is a normalized value, so means are avoided entirely.)
- Only the competition data. No downloads, no hard-coded game IDs, and re-running the
  notebook must reproduce the same `features.csv`.
- Submission: copy the template notebook (keep it **private**, rename it), write features
  in section 4, Save Version → Save & Run All until the last cell prints
  `All checks passed`, Share it with host account **oguzozturk1** (Can view, do **not**
  make it public), then submit a writeup with the notebook link before the deadline.
  The judges judge the last version saved before the deadline. Section 6 (automatic
  check) must **not** be changed.

## Leakage policy (our own rule, stricter than the template)

- **In-game features** describe the *process* inside the game (pitches thrown, swings,
  contact), exactly like the template's own example feature `called_strikes`. They do
  **not** use the game's result: no runs, no `events`, no `woba_value` / `babip_value` /
  `iso_value`, no `delta_run_exp` / `delta_home_win_exp`, no `post_*` scores, no win
  expectancy. A feature that encodes "this team won" would be leakage, so none of
  those columns is used anywhere.
- **Rolling features** (group F) use only games *before* the game in question, within the
  same season, and are plain sums over the previous 3 or 7 games (0 when the team has
  played no earlier game that season). Nothing from the game itself, and nothing from
  a later game, enters them.
- "Batting team" / "pitching team" come from the template's section 2 rule:
  `inning_topbot == 'Top'` → home team pitches, away team bats; `'Bot'` → the reverse.
  All per-team features are computed from that team's own pitching rows or batting
  rows, never from the opponent's rows.

## Column notes (all verified against the Data tab column dictionary)

- Pitch-type buckets use `pitch_type` codes. Verified codes: FF (4-seam), SI (sinker),
  SL (slider), CH (changeup). Breaking = SL, CU, KC, SV; offspeed = CH, FS, FO, ST —
  these are the standard Statcast codes; **verify the code list against the real data
  before final submission** (the dictionary only names FF/SI/SL/CH explicitly). SI and
  FC (cutter) are deliberately in no bucket: they are fastball variants, still counted
  in `pitch_total` and `vel_sum`.
- A "swing" is defined by `description` in
  {`swinging_strike`, `swinging_strike_blocked`, `foul`, `foul_tip`, `hit_into_play`,
  `foul_bunt`, `missed_bunt`}. This is an assumption: **verify the `description` value
  distribution in the real data before final submission.**
- A batted ball is `type == 'X'`. `launch_speed`, `launch_angle`,
  `launch_speed_angle`, `hit_distance_sc`, `bb_type` are populated only on batted
  balls; counts/sums over them are 0 when a team has no batted ball in a game.
- `zone` 1–9 is inside the strike zone, 11–14 outside it (catcher's view; no zone 10).
  Corner zones are 1, 3, 7, 9.
- `bat_speed` / `swing_length` exist only from 2023 and only on swings → the two
  features using them are listed in `EXEMPT_FEATURES`.
- `game_date` is used only to order games within a season for the rolling features.

## Feature list — 36 features

### A. Pitching process (team's own pitching rows) — 16 features

| # | Name | Definition | Columns used | Why it should predict outcomes |
|---|------|-----------|--------------|----------------------------------|
| A1 | `pitch_total` | Number of pitches thrown by the team's pitchers | (row count, pitching side) | Total workload in the game; high pitch counts strain the staff and correlate with long, high-scoring games |
| A2 | `fastball_count` | Number of four-seam fastballs thrown | `pitch_type == 'FF'` | Fastball-heavy game plans; how much a staff leans on its heater |
| A3 | `breaking_count` | Number of breaking balls thrown (SL/CU/KC/SV) | `pitch_type` | Breaking-ball volume; staffs that can land breaking stuff control at-bats |
| A4 | `offspeed_count` | Number of offspeed pitches thrown (CH/FS/FO/ST) | `pitch_type` | Changeup/splitter usage; speed-change weapons that disrupt timing |
| A5 | `called_strikes` | Number of called strikes thrown (the template's own example feature) | `description == 'called_strike'` | Command: getting called strikes means pitches are painting the zone |
| A6 | `swinging_strikes` | Number of swinging strikes thrown | `description == 'swinging_strike'` | Swing-and-miss stuff; the purest single-pitch dominance signal |
| A7 | `balls_in_play_against` | Number of balls put in play against the team's pitching | `type == 'X'` | Contact allowed; fewer balls in play means more strikeouts/walks-only traffic |
| A8 | `chase_pitches` | Number of pitches thrown outside the strike zone | `zone` in 11–14 | Willingness to expand the zone and hunt chases |
| A9 | `corner_pitches` | Number of pitches in the four corner zones | `zone` in {1,3,7,9} | Edge command; corners are where called strikes and weak contact live |
| A10 | `two_strike_pitches` | Number of pitches thrown with 2 strikes already in the count | `strikes == 2` | Workload in putaway counts; finishing ability |
| A11 | `risp_pitches` | Number of pitches thrown with a runner on 2nd or 3rd | `on_2b`, `on_3b` not null | Pressure volume; how much high-leverage pitching the staff had to do |
| A12 | `first_pitch_strikes` | Number of first pitches of a plate appearance that were strikes | `pitch_number == 1`, `type == 'S'` | Getting ahead 0-1 is the biggest single driver of plate-appearance outcomes |
| A13 | `vel_sum` | Sum of release speed over all pitches thrown (mph) | `release_speed` | Total velocity thrown; combines staff velocity with workload |
| A14 | `spin_sum` | Sum of spin rate over all pitches thrown (rpm) | `release_spin_rate` | Total spin thrown; spin is the engine of movement and whiffs |
| A15 | `break_z_sum` | Sum of absolute vertical break over all pitches (inches) | `api_break_z_with_gravity` | Total vertical movement thrown; ride/drop that beats barrels |
| A16 | `break_x_sum` | Sum of absolute horizontal break over all pitches (inches) | `api_break_x_arm` | Total horizontal movement thrown; sweep/run that misses bats |

### B. Quality of contact (team's own batting rows) — 10 features

| # | Name | Definition | Columns used | Why it should predict outcomes |
|---|------|-----------|--------------|----------------------------------|
| B1 | `hard_hit_count` | Number of batted balls with exit velocity ≥ 95 mph | `type == 'X'`, `launch_speed >= 95` | Hard contact is the strongest single predictor of hits and extra-base hits |
| B2 | `barrel_count` | Number of batted balls classified as Barrels | `launch_speed_angle == 6` | Barrels are the highest-value contact in the game |
| B3 | `solid_contact_count` | Number of batted balls classified Solid Contact or Barrel | `launch_speed_angle` in {5, 6} | Quality-contact volume beyond just barrels |
| B4 | `exit_velo_sum` | Sum of exit velocity over all batted balls (mph) | `launch_speed` | Total exit velocity; combines how hard and how often the team squared balls up |
| B5 | `hit_distance_sum` | Sum of projected batted-ball distance over all batted balls (feet) | `hit_distance_sc` | Total distance hit; power output in the game |
| B6 | `ground_ball_count` | Number of ground balls hit | `bb_type == 'ground_ball'` | Ground-ball tendency; low-value contact that rarely leaves the yard |
| B7 | `line_drive_count` | Number of line drives hit | `bb_type == 'line_drive'` | Line drives are the highest-BABIP batted-ball type |
| B8 | `fly_ball_count` | Number of fly balls hit | `bb_type == 'fly_ball'` | Fly-ball volume; the raw material for home runs (and easy outs) |
| B9 | `bat_speed_sum` | Sum of bat speed over all swings (mph) — **EXEMPT** (2023+ only) | `bat_speed` | Total bat speed; the physical engine behind hard contact |
| B10 | `swing_length_sum` | Sum of swing length over all swings (feet) — **EXEMPT** (2023+ only) | `swing_length` | Total swing length; longer swings trade coverage for power |

### C. Plate discipline (team's own batting rows) — 3 features

| # | Name | Definition | Columns used | Why it should predict outcomes |
|---|------|-----------|--------------|----------------------------------|
| C1 | `chase_swings` | Number of swings at pitches outside the strike zone | `zone` in 11–14, `description` in swing set | Chasing is the clearest plate-discipline failure; it produces weak contact and strikeouts |
| C2 | `balls_taken` | Number of pitches taken for a ball | `description == 'ball'` | Patience; taking balls works counts in the batter's favour |
| C3 | `swing_count` | Number of swings in total | `description` in swing set | Overall aggression; how often the team offers at pitches |

### D. Staff usage (team's own pitching rows) — 2 features

| # | Name | Definition | Columns used | Why it should predict outcomes |
|---|------|-----------|--------------|----------------------------------|
| D1 | `pitchers_used` | Number of distinct pitchers the team used | `pitcher` (distinct count) | Bullpen usage; many arms means the starter exited early or the game was long |
| D2 | `bullpen_pitches` | Number of pitches thrown by pitchers other than the team's first pitcher of the game | `pitcher`, first pitcher of the game | Bullpen workload in the game; heavy bullpen days drain the next days' staff |

### E. Rolling form (prior games only, same season) — 5 features

All five are plain sums over the team's previous games in the same season
(0 when the team has no earlier game that season). Computed in a second pass
after the per-game aggregates, with games ordered by `game_date` then `game_pk`.

| # | Name | Definition | Based on | Why it should predict outcomes |
|---|------|-----------|----------|----------------------------------|
| E1 | `prior_called_strikes_7g` | Called strikes thrown in the previous 7 games | `called_strikes`, last 7 games | Recent command form of the whole staff |
| E2 | `prior_pitch_total_3g` | Pitches thrown in the previous 3 games | `pitch_total`, last 3 games | Short-term staff workload / bullpen fatigue |
| E3 | `prior_hard_hits_7g` | Hard-hit balls (≥95 mph) in the previous 7 games | `hard_hit_count`, last 7 games | Recent quality-of-contact form of the lineup |
| E4 | `prior_bullpen_pitches_3g` | Bullpen pitches in the previous 3 games | `bullpen_pitches`, last 3 games | Bullpen fatigue; the most actionable short-term fatigue signal |
| E5 | `prior_swinging_strikes_7g` | Swinging strikes thrown in the previous 7 games | `swinging_strikes`, last 7 games | Recent swing-and-miss form of the staff |

## Coverage / 95%-rule check

- Groups A, C, D and E use columns present in ≥95% of games (per the Data tab). Their
  values are counts/sums that default to 0, so they are never empty: 100% coverage.
- Group B (except B9/B10) uses `launch_speed`, `launch_speed_angle`, `hit_distance_sc`,
  `bb_type`, populated on batted balls. A team-game with zero batted balls is
  practically impossible; the value is 0 in that case, not empty.
- B9 (`bat_speed_sum`) and B10 (`swing_length_sum`) use columns that do not exist
  before 2023 → they are empty for 2016–2022 and must be listed in
  `EXEMPT_FEATURES`. The automatic check exempts them from the 95% rule and the
  whole-season rule. `features.py` returns NaN (not 0) for these in seasons where the
  column is absent, so the exemption is honest.
- No feature is constant across all rows (counts vary game to game by construction).
- No feature uses `events`, `woba_value`, `babip_value`, `iso_value`, `delta_run_exp`,
  `delta_home_win_exp`, `home_win_exp`, `post_*` scores or any run total.

## What I could NOT verify from public pages (entrant must check after joining)

1. **Prize split** — total $10,000 cash is confirmed; how much 1st/2nd/3rd get is not
   in the Rules text. Check the Prizes sidebar on the logged-in competition page.
2. **Judging criteria / rubric** — this is a Community Hackathon judged by a panel of
   judges (per Kaggle's hackathon documentation), but the specific rubric for this
   competition was not visible on any public page I could read. Check the Overview /
   writeup template after joining.
3. **Maximum team size** — solo entry is allowed ("a Team is one or more
   Participants"), but the maximum team size number is only shown on the logged-in page.
4. **Pitch-type code list** — the dictionary names FF/SI/SL/CH explicitly; the
   breaking/offspeed buckets assume the standard Statcast codes (CU, KC, SV, FS, FO,
   ST). Verify against the real data.
5. **`description` value distribution** — the swing definition assumes the standard
   Statcast description strings. Verify against the real data.
6. **AI use** — the Rules contain no mention of AI at all. The only related clause is
   the warranty (Rule 14a) that the submission is the entrant's "own original work".
   Our approach: AI as a coding assistant, feature design decisions the entrant's own,
   honest disclosure in the writeup (see WRITEUP_DRAFT.md).
