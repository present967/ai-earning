"""
Baseball Feature Design Hackathon — feature implementation.

Mirrors the official template notebook's flow:
  1. Setup: find the 11 season files (2016-2026).
  2. Readers: read_season() adds pitching_team / batting_team.
  3. Section 4: team_features(game_df, team) -> dict of features for one team in one game.
  4. Section 5: compute features for every game, then a second pass adds the
     rolling-form features (prior games only, same season), and write features.csv.

Rules honoured (from the template's "features.csv in short"):
  * One row per team per game; columns game_pk, team, then 25-50 features.
  * Names: lowercase/digits/underscores, <= 60 chars, unique.
  * Values: numbers only, no infinities, no constant columns.
  * Every feature present in >= 95% of rows and in every season, EXCEPT features
    listed in EXEMPT_FEATURES (they use columns that do not exist in every season).
  * ONLY raw aggregates: counts, totals, sums, distances, durations.
    NO percentages, ratios, "per X", normalized/scaled values, NO trained/ML features.
    (That is why there is no "average velocity" or "strike rate" here — only sums
    and counts.)
  * Only the competition data; deterministic (re-running gives the same file).

Leakage policy: in-game features describe the *process* inside the game (pitches,
swings, contact) and never use the game's result — no runs, no `events`, no
`woba_value` / `babip_value` / `iso_value`, no `delta_run_exp` / win expectancy,
no `post_*` scores. Rolling features use only games BEFORE the game in question,
within the same season.

Local testing: set KAGGLE_BASEBALL_DATA_DIR to a folder with season files and
KAGGLE_BASEBALL_OUTPUT for the output path. On Kaggle both default to the
template's paths (/kaggle/input and /kaggle/working/features.csv).
"""

import os
import time

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Setup (template section 1)
# --------------------------------------------------------------------------

SEASONS = list(range(2016, 2027))
OUTPUT_PATH = os.environ.get("KAGGLE_BASEBALL_OUTPUT", "/kaggle/working/features.csv")


def find_data_dir(root=None):
    root = root or os.environ.get("KAGGLE_BASEBALL_DATA_DIR", "/kaggle/input")
    for folder, _, files in os.walk(root):
        if any(f.startswith("statcast_data_season_") for f in files):
            return folder
    raise FileNotFoundError(
        "No statcast_data_season_*.csv found under %s. "
        "Add the competition data to this notebook with 'Add Input'." % root
    )


DATA_DIR = find_data_dir()

# --------------------------------------------------------------------------
# Readers (template section 2)
# --------------------------------------------------------------------------

def read_season(season):
    """Read one season file; add pitching_team / batting_team.

    inning_topbot == 'Top' -> home team pitches, away team bats.
    inning_topbot == 'Bot' -> away team pitches, home team bats.
    """
    path = os.path.join(DATA_DIR, "statcast_data_season_%d.csv" % season)
    df = pd.read_csv(path, low_memory=False)
    df["pitching_team"] = np.where(
        df["inning_topbot"] == "Top", df["home_team"], df["away_team"]
    )
    df["batting_team"] = np.where(
        df["inning_topbot"] == "Top", df["away_team"], df["home_team"]
    )
    return df


# --------------------------------------------------------------------------
# Section 4: features
# --------------------------------------------------------------------------

# Features using one of the nine columns that do not exist in every season.
# The automatic check does not apply the 95% rule or the whole-season rule to them.
EXEMPT_FEATURES = ["bat_speed_sum", "swing_length_sum"]

# Pitch-type buckets (standard Statcast codes; verify against the real data —
# the column dictionary names FF/SI/SL/CH explicitly). SI (sinker) and FC
# (cutter) are fastball variants and sit in no bucket; they still count in
# pitch_total and vel_sum.
FASTBALL = {"FF"}
BREAKING = {"SL", "CU", "KC", "SV"}
OFFSPEED = {"CH", "FS", "FO", "ST"}

# Descriptions that indicate the batter swung. Assumption — verify the
# `description` value distribution in the real data before final submission.
SWING_DESCRIPTIONS = {
    "swinging_strike",
    "swinging_strike_blocked",
    "foul",
    "foul_tip",
    "hit_into_play",
    "foul_bunt",
    "missed_bunt",
}

OUTSIDE_ZONES = (11, 12, 13, 14)
CORNER_ZONES = (1, 3, 7, 9)

# (rolling window in games, source feature, rolling feature name)
ROLLING_SPECS = [
    (7, "called_strikes", "prior_called_strikes_7g"),
    (3, "pitch_total", "prior_pitch_total_3g"),
    (7, "hard_hit_count", "prior_hard_hits_7g"),
    (3, "bullpen_pitches", "prior_bullpen_pitches_3g"),
    (7, "swinging_strikes", "prior_swinging_strikes_7g"),
]

FEATURE_COLUMNS = [
    # A. Pitching process
    "pitch_total", "fastball_count", "breaking_count", "offspeed_count",
    "called_strikes", "swinging_strikes", "balls_in_play_against",
    "chase_pitches", "corner_pitches", "two_strike_pitches", "risp_pitches",
    "first_pitch_strikes", "vel_sum", "spin_sum", "break_z_sum", "break_x_sum",
    # B. Quality of contact
    "hard_hit_count", "barrel_count", "solid_contact_count", "exit_velo_sum",
    "hit_distance_sum", "ground_ball_count", "line_drive_count",
    "fly_ball_count", "bat_speed_sum", "swing_length_sum",
    # C. Plate discipline
    "chase_swings", "balls_taken", "swing_count",
    # D. Staff usage
    "pitchers_used", "bullpen_pitches",
    # E. Rolling form (added in the second pass)
    "prior_called_strikes_7g", "prior_pitch_total_3g", "prior_hard_hits_7g",
    "prior_bullpen_pitches_3g", "prior_swinging_strikes_7g",
]


def _count(mask):
    return int(mask.sum())


def team_features(game_df, team):
    """Return {feature_name: value} for one team in one game.

    `game_df` is all pitches of one game; `team` is a team abbreviation.
    All values are plain counts/sums (no ratios, no means, no percentages).
    """
    pitched = game_df[game_df["pitching_team"] == team]
    batted = game_df[game_df["batting_team"] == team]
    in_play = batted[batted["type"] == "X"]  # batted balls
    swings = batted[batted["description"].isin(SWING_DESCRIPTIONS)]

    first_pitcher = pitched["pitcher"].iloc[0]

    feats = {}

    # --- A. Pitching process (team's own pitching) ---
    feats["pitch_total"] = len(pitched)
    feats["fastball_count"] = _count(pitched["pitch_type"].isin(FASTBALL))
    feats["breaking_count"] = _count(pitched["pitch_type"].isin(BREAKING))
    feats["offspeed_count"] = _count(pitched["pitch_type"].isin(OFFSPEED))
    feats["called_strikes"] = _count(pitched["description"] == "called_strike")
    feats["swinging_strikes"] = _count(pitched["description"] == "swinging_strike")
    feats["balls_in_play_against"] = _count(pitched["type"] == "X")
    feats["chase_pitches"] = _count(pitched["zone"].isin(OUTSIDE_ZONES))
    feats["corner_pitches"] = _count(pitched["zone"].isin(CORNER_ZONES))
    feats["two_strike_pitches"] = _count(pitched["strikes"] == 2)
    feats["risp_pitches"] = _count(pitched["on_2b"].notna() | pitched["on_3b"].notna())
    feats["first_pitch_strikes"] = _count(
        (pitched["pitch_number"] == 1) & (pitched["type"] == "S")
    )
    feats["vel_sum"] = float(pitched["release_speed"].sum())
    feats["spin_sum"] = float(pitched["release_spin_rate"].sum())
    feats["break_z_sum"] = float(pitched["api_break_z_with_gravity"].abs().sum())
    feats["break_x_sum"] = float(pitched["api_break_x_arm"].abs().sum())

    # --- B. Quality of contact (team's own batting) ---
    feats["hard_hit_count"] = _count(in_play["launch_speed"] >= 95)
    feats["barrel_count"] = _count(in_play["launch_speed_angle"] == 6)
    feats["solid_contact_count"] = _count(in_play["launch_speed_angle"] >= 5)
    feats["exit_velo_sum"] = float(in_play["launch_speed"].sum())
    feats["hit_distance_sum"] = float(in_play["hit_distance_sc"].sum())
    feats["ground_ball_count"] = _count(in_play["bb_type"] == "ground_ball")
    feats["line_drive_count"] = _count(in_play["bb_type"] == "line_drive")
    feats["fly_ball_count"] = _count(in_play["bb_type"] == "fly_ball")
    # Bat-tracking columns exist only from 2023 and only on swings: NaN (not 0)
    # where the column is absent, so these features stay honest and exempt.
    if "bat_speed" in game_df.columns:
        feats["bat_speed_sum"] = float(swings["bat_speed"].sum())
    else:
        feats["bat_speed_sum"] = np.nan
    if "swing_length" in game_df.columns:
        feats["swing_length_sum"] = float(swings["swing_length"].sum())
    else:
        feats["swing_length_sum"] = np.nan

    # --- C. Plate discipline (team's own batting) ---
    feats["chase_swings"] = _count(
        swings["zone"].isin(OUTSIDE_ZONES)
    )
    feats["balls_taken"] = _count(batted["description"] == "ball")
    feats["swing_count"] = len(swings)

    # --- D. Staff usage (team's own pitching) ---
    feats["pitchers_used"] = int(pitched["pitcher"].nunique())
    feats["bullpen_pitches"] = _count(pitched["pitcher"] != first_pitcher)

    return feats


# --------------------------------------------------------------------------
# Section 5: compute the features and write features.csv
# --------------------------------------------------------------------------

def add_rolling_features(features):
    """Add group-E features: sums over the team's previous games, same season.

    Games are ordered by (game_date, game_pk) within each season. A team with
    no earlier game that season gets 0 (a sum over zero games), never NaN.
    """
    for window, source, target in ROLLING_SPECS:
        features[target] = 0.0
    features["season"] = features["game_date"].str[:4]
    for season, sdf in features.groupby("season"):
        for team, tdf in sdf.groupby("team"):
            tdf = tdf.sort_values(["game_date", "game_pk"])
            for window, source, target in ROLLING_SPECS:
                vals = (
                    tdf[source].shift(1).rolling(window, min_periods=1).sum()
                )
                features.loc[tdf.index, target] = vals.fillna(0).values
    return features.drop(columns=["season"])


def main():
    print("Step 5: computing features for all %d seasons (%d-%d)"
          % (len(SEASONS), SEASONS[0], SEASONS[-1]))
    start = time.time()
    rows = []
    total_games = 0
    for season in SEASONS:
        path = os.path.join(DATA_DIR, "statcast_data_season_%d.csv" % season)
        if not os.path.isfile(path):
            print("  %d: file missing, skipped" % season)
            continue
        sdf = read_season(season)
        n_games = sdf["game_pk"].nunique()
        total_games += n_games
        for game_pk, g in sdf.groupby("game_pk", sort=False):
            home_t = g["home_team"].iloc[0]
            away_t = g["away_team"].iloc[0]
            game_date = g["game_date"].iloc[0]
            for team in (home_t, away_t):
                rec = {"game_pk": int(game_pk), "team": team,
                       "game_date": game_date}
                rec.update(team_features(g, team))
                rows.append(rec)
        print("  %d: %d games done (%.0f s)" % (season, n_games, time.time() - start))

    features = pd.DataFrame(rows)
    features = add_rolling_features(features)

    # Final column order: game_pk, team, then the features in FEATURE_COLUMNS order.
    features = features[["game_pk", "team"] + FEATURE_COLUMNS]
    features.to_csv(OUTPUT_PATH, index=False)
    print("features.csv written to %s: %d rows (%d games, two rows per game), "
          "%d feature column(s)."
          % (OUTPUT_PATH, len(features), total_games, len(FEATURE_COLUMNS)))

    # ---- Light self-check (mirrors the spirit of the template's section 6) ----
    problems = []
    for c in FEATURE_COLUMNS:
        if not pd.api.types.is_numeric_dtype(features[c]):
            problems.append("%s: not numeric" % c)
        if np.isinf(features[c].astype(float)).any():
            problems.append("%s: infinite values" % c)
        frac_empty = features[c].isna().mean()
        if c in EXEMPT_FEATURES:
            if frac_empty >= 1.0:
                problems.append("%s: empty in every row" % c)
        elif frac_empty > 0.05:
            problems.append("%s: %.1f%% empty (limit 5%%)" % (c, frac_empty * 100))
        if features[c].nunique(dropna=True) <= 1:
            problems.append("%s: constant across all rows" % c)
    if problems:
        print("SELF-CHECK PROBLEMS:")
        for p in problems:
            print("  - " + p)
    else:
        print("Self-check OK: %d features, all numeric, no infinities, "
              "no constant columns, coverage within the 95%% rule "
              "(exempt: %s)." % (len(FEATURE_COLUMNS), ", ".join(EXEMPT_FEATURES)))
    return features


if __name__ == "__main__":
    main()
