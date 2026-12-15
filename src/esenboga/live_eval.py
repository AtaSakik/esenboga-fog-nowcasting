"""Verification of the real-time forecast record (app/live_log.py), frozen at config.LIVE_END.

Pure functions shared by scripts/11_live_season.py and the tests. The observations are the
ones the deployed system itself used to verify its forecasts (one value per half-hourly valid
time), so every forecast in a comparison is scored against the same outcomes.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from .config import GRID_FREQ, RVR_CAT_I_M, RVR_CAT_II_M, VIS_FOG_M
from .metrics import block_bootstrap, categorical_scores


def load_record(path: Path, until: str) -> pd.DataFrame:
    """All fog forecasts of the log issued before ``until`` (every mode, verified or not)."""
    with sqlite3.connect(path) as con:
        df = pd.read_sql_query("SELECT * FROM predictions WHERE target = 'fog'", con)
    for col in ("issue_time", "valid_time", "created_at"):
        df[col] = pd.to_datetime(df[col], utc=True, format="ISO8601")
    df = df[df["issue_time"] < pd.Timestamp(until)]
    return df.sort_values(["issue_time", "horizon"]).reset_index(drop=True)


def observed(df: pd.DataFrame, column: str = "obs_vis") -> pd.Series:
    """Observation used for verification on the regular half-hourly grid (NaN where missing)."""
    obs = (df.dropna(subset=["obs_vis"]).drop_duplicates("valid_time")
             .set_index("valid_time")[column].sort_index())
    if obs.empty:
        return obs
    return obs.reindex(pd.date_range(obs.index[0], obs.index[-1], freq=GRID_FREQ))


def persistence(issue_time, vis: pd.Series) -> np.ndarray:
    """Persistence: fog at the valid time if fog was observed at the issue time (NaN if unknown)."""
    v = vis.reindex(pd.DatetimeIndex(issue_time)).to_numpy(float)
    out = (v < VIS_FOG_M).astype(float)
    out[np.isnan(v)] = np.nan
    return out


def onsets_dissipations(vis: pd.Series) -> tuple[pd.DatetimeIndex, pd.DatetimeIndex]:
    """Onsets (fog after at least 2 h without fog) and dissipations (no fog after at least 1 h
    of fog), defined exactly as in the test-season analysis (scripts/05_evaluate.py)."""
    fog = (vis < VIS_FOG_M).astype(float).where(vis.notna())
    prev4 = pd.concat([fog.shift(k) for k in range(1, 5)], axis=1)
    prev2 = pd.concat([fog.shift(k) for k in range(1, 3)], axis=1)
    onset = (fog == 1) & (prev4 == 0).all(axis=1)
    dissip = (fog == 0) & (prev2 == 1).all(axis=1)
    return fog.index[onset.to_numpy()], fog.index[dissip.to_numpy()]


def ils_category(rvr_min: float) -> str:
    """ILS category required by the lowest RVR (same class limits as the RVR target)."""
    if np.isnan(rvr_min) or rvr_min >= RVR_CAT_I_M:
        return "CAT I"
    return "CAT II" if rvr_min >= RVR_CAT_II_M else "CAT III"


def leads_flagged(fc: pd.DataFrame, valid_time: pd.Timestamp, factor: float = 1.0) -> list[int]:
    """Lead times whose forecast valid at ``valid_time`` reached ``factor`` x its threshold."""
    sub = fc[fc["valid_time"] == valid_time]
    return sorted(int(h) for h in sub.loc[sub["prob"] >= factor * sub["threshold"], "horizon"])


def episodes(vis: pd.Series, rvr: pd.Series, fc: pd.DataFrame) -> pd.DataFrame:
    """One row per fog episode (from an onset to the last fog slot before the next onset) with
    the warnings (p >= threshold) and watches (p >= threshold / 2) valid at the onset."""
    on, dis = onsets_dissipations(vis)
    fog_t = vis.index[(vis < VIS_FOG_M).to_numpy()]
    rows = []
    for k, t0 in enumerate(on):
        t_next = on[k + 1] if k + 1 < len(on) else vis.index[-1] + pd.Timedelta(minutes=1)
        slots = fog_t[(fog_t >= t0) & (fog_t < t_next)]
        t1 = slots[-1]
        in_ep = fc[(fc["horizon"] == 1) & fc["valid_time"].isin(slots)]
        hit1 = int((in_ep["prob"] >= in_ep["threshold"]).sum())
        end = dis[(dis > t1) & (dis < t_next)][:1]       # the episode's own dissipation, if any
        cleared = []                       # leads whose forecast valid at the dissipation said "no fog"
        if len(end):
            sub = fc[fc["valid_time"] == end[0]]
            cleared = sorted(int(h) for h in sub.loc[sub["prob"] < sub["threshold"], "horizon"])
        rows.append({
            "episode": k + 1, "onset": t0, "last_fog": t1, "fog_slots": len(slots),
            "span_h": (t1 - t0).total_seconds() / 3600 + 0.5,
            "min_vis": float(vis.loc[t0:t1].min()), "min_rvr": float(rvr.loc[t0:t1].min()),
            "category": ils_category(float(rvr.loc[t0:t1].min())),
            "warned_leads": leads_flagged(fc, t0), "watched_leads": leads_flagged(fc, t0, 0.5),
            "hits_1h": hit1, "forecasts_1h": len(in_ep),
            "dissipation": end[0] if len(end) else pd.NaT, "cleared_leads": cleared,
        })
    return pd.DataFrame(rows)


def compare(y: np.ndarray, f_model: np.ndarray, f_ref: np.ndarray, days: np.ndarray,
            n_boot: int = 2000, seed: int = 0) -> dict:
    """Scores of a reference forecast and the CSI difference model - reference on the cases
    where both are defined, with a day-block bootstrap 95 % interval."""
    ok = ~(np.isnan(f_model) | np.isnan(f_ref) | np.isnan(y))
    y, fm, fr, d = y[ok].astype(int), f_model[ok] >= 0.5, f_ref[ok] >= 0.5, days[ok]
    sm, sr = categorical_scores(y, fm), categorical_scores(y, fr)

    def dcsi(yy, a, b):
        return categorical_scores(yy, a)["CSI"] - categorical_scores(yy, b)["CSI"]

    lo, hi, _ = block_bootstrap(dcsi, [y, fm, fr], d, n_boot=n_boot, seed=seed)
    return {"n": int(ok.sum()), "events": int(y.sum()), "ref": sr, "model": sm,
            "dCSI": sm["CSI"] - sr["CSI"], "dCSI_lo": lo, "dCSI_hi": hi}


def main_weather(wx_lists: list[list[str]]) -> str:
    """Phenomenon behind a low-visibility episode from the present-weather groups of its reports:
    fog (any FG group) takes precedence, then snow, rain/drizzle and mist."""
    groups = " ".join(" ".join(w) for w in wx_lists)
    for code in ("FG", "SN", "RA", "DZ", "BR"):
        if code in groups:
            return code
    return "–"
