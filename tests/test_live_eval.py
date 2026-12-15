import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from esenboga.live_eval import (compare, episodes, load_record, main_weather,  # noqa: E402
                                observed, onsets_dissipations, persistence)

CLEAR, FOG = 9999.0, 300.0


def _vis(pattern: str, start="2026-12-11 00:20") -> pd.Series:
    """'.' = clear slot, 'F' = fog slot (half-hourly)."""
    idx = pd.date_range(start, periods=len(pattern), freq="30min", tz="UTC")
    return pd.Series([FOG if c == "F" else CLEAR for c in pattern], index=idx)


def test_onsets_and_dissipations_follow_the_test_season_definition():
    #            onset after 4 clear slots; 3 clear slots do not start a new episode; 4 do
    vis = _vis("....FF...F....F...")
    on, dis = onsets_dissipations(vis)
    assert list(on) == [vis.index[4], vis.index[14]]
    # dissipation = first clear slot after at least two fog slots
    assert list(dis) == [vis.index[6]]


def test_a_missing_observation_never_counts_as_clear():
    vis = _vis("....F")
    vis.iloc[1] = np.nan
    on, _ = onsets_dissipations(vis)
    assert len(on) == 0


def test_persistence_uses_the_observation_at_the_issue_time():
    vis = _vis("..F.")
    issue = vis.index[[1, 2, 3]].append(pd.DatetimeIndex([vis.index[-1] + pd.Timedelta(hours=1)]))
    out = persistence(issue, vis)
    assert out[:3].tolist() == [0.0, 1.0, 0.0]
    assert np.isnan(out[3])


def test_episode_reports_the_warnings_valid_at_its_onset():
    vis = _vis("....FFFF....")
    rvr = pd.Series(2000.0, index=vis.index)
    rvr.iloc[5] = 275.0
    onset = vis.index[4]
    fc = pd.DataFrame({"valid_time": [onset] * 3 + [vis.index[5]],
                       "horizon": [1, 2, 3, 1],
                       "prob": [0.50, 0.25, 0.10, 0.9],
                       "threshold": [0.40, 0.40, 0.40, 0.40]})
    ep = episodes(vis, rvr, fc).iloc[0]
    assert ep["onset"] == onset and ep["fog_slots"] == 4 and ep["span_h"] == 2.0
    assert ep["warned_leads"] == [1] and ep["watched_leads"] == [1, 2]
    assert ep["category"] == "CAT III" and ep["min_rvr"] == 275.0
    # 1-h forecasts valid inside the episode: at the onset (0.50) and one slot later (0.90)
    assert (ep["hits_1h"], ep["forecasts_1h"]) == (2, 2)


def test_compare_scores_only_cases_where_both_forecasts_exist():
    y = np.array([1, 1, 0, 0, 1], float)
    model = np.array([1, 1, 0, 1, 0], float)
    ref = np.array([1, 0, 0, 0, np.nan])
    c = compare(y, model, ref, days=np.array([0, 0, 1, 1, 2]), n_boot=50)
    assert c["n"] == 4 and c["events"] == 2
    assert c["model"]["CSI"] == 2 / 3 and c["ref"]["CSI"] == 0.5
    assert abs(c["dCSI"] - (2 / 3 - 0.5)) < 1e-12


def test_load_record_freezes_the_record_at_the_cutoff(tmp_path):
    db = tmp_path / "log.sqlite"
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE predictions (issue_time TEXT, horizon INTEGER, target TEXT, prob REAL,"
                    " threshold REAL, valid_time TEXT, mode TEXT, created_at TEXT, observed INTEGER,"
                    " obs_vis REAL, obs_rvr REAL)")
        rows = [("2026-12-14T23:50:00+00:00", 1, "fog", 0.1, 0.4, "2026-12-15T00:50:00+00:00", "live",
                 "2026-12-14T23:58:00+00:00", 0, 9999.0, 2000.0),
                ("2026-12-15T00:20:00+00:00", 1, "fog", 0.1, 0.4, "2026-12-15T01:20:00+00:00", "live",
                 "2026-12-15T00:28:00+00:00", 0, 9999.0, 2000.0),
                ("2026-12-14T23:50:00+00:00", 1, "rvr550", 0.1, 0.4, "2026-12-15T00:50:00+00:00", "live",
                 "2026-12-14T23:58:00+00:00", 0, 9999.0, 2000.0)]
        con.executemany("INSERT INTO predictions VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
    rec = load_record(db, "2026-12-15T00:00:00+00:00")
    assert len(rec) == 1 and rec["target"].eq("fog").all()
    vis = observed(rec)
    assert vis.index[0] == pd.Timestamp("2026-12-15T00:50:00Z") and vis.iloc[0] == 9999.0


def test_fog_takes_precedence_over_precipitation_in_the_episode_weather():
    assert main_weather([["-SN"], ["SN"], ["SN", "BR"]]) == "SN"
    assert main_weather([["BR"], ["BCFG"], ["FG"]]) == "FG"
    assert main_weather([[], []]) == "–"
