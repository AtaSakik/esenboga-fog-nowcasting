"""Step 11 – real-time verification in the first weeks of the 2026/27 fog season.

The deployed system (GitHub Actions + Pages) logs every forecast and verifies it against the
METARs observed later (app/live_log.py, branch 'live-data'). This step freezes that record at
config.LIVE_END and evaluates it:
  * the LightGBM forecasts logged in real time (mode='live') against persistence and the METAR
    TREND (1-2 h) on identical cases, with day-block bootstrap 95 % intervals for the CSI
    difference, and against the TAF inside the newest 30-day AWC window;
  * every fog episode: onset, duration, lowest visibility/RVR and the warnings valid at the onset;
  * completeness of the record (real-time and catch-up issue times);
  * figure results/figures/{en,tr}/live_season.png.

Inputs : logs/live_predictions.sqlite (frozen copy of the 'live-data' branch; --refresh copies it),
         data/raw/live/LTAC_IEM_*.csv.gz  (python src/esenboga/download.py iem-period ...),
         data/raw/taf/LTAC_TAF_AWC_*.txt  (python src/esenboga/download.py awc-taf)
Outputs: results/tables/live_season.csv, live_taf.csv, live_episodes.csv, live_season.json
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from esenboga.baselines import taf_forecasts, trend_forecasts, vis_to_event  # noqa: E402
from esenboga.config import GRID_FREQ, LIVE_END, LOGS, RAW_LIVE, RAW_TAF, STATION, TABLES  # noqa: E402
from esenboga.live_eval import (compare, episodes, load_record, main_weather, observed,  # noqa: E402
                                persistence)
from esenboga.metar import parse_metar  # noqa: E402
from esenboga.metrics import brier, categorical_scores  # noqa: E402
from esenboga.plots import PAGE_W, T, save, setup_style  # noqa: E402
from esenboga.taf import TafArchive, read_ogimet_taf_file  # noqa: E402

RECORD = LOGS / "live_predictions.sqlite"
# lead time -> (colour, line style); colours checked for colour-vision deficiencies, the line
# styles keep the leads apart in greyscale print
LEAD_STYLE = {1: ("#1b6ca8", "-"), 3: ("#d95f02", "--"), 6: ("#6a3d9a", ":")}
MON = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       "tr": ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]}
KEYS = ["hits", "false_alarms", "misses", "POD", "FAR", "CSI", "HSS"]


def refresh_record() -> None:
    """Copy the newest record of the 'live-data' branch over the frozen copy in logs/."""
    subprocess.run(["git", "fetch", "-q", "origin", "live-data"], cwd=ROOT, check=True, timeout=120)
    blob = subprocess.run(["git", "show", "origin/live-data:live_predictions.sqlite"], cwd=ROOT,
                          check=True, capture_output=True, timeout=120).stdout
    RECORD.write_bytes(blob)
    print(f"record refreshed: {len(blob) / 1e6:.1f} MB -> {RECORD.relative_to(ROOT)}")


def load_reports() -> pd.DataFrame:
    """Raw METAR/SPECI text of the real-time period (IEM, original reports only)."""
    frames = []
    for f in sorted(glob.glob(str(RAW_LIVE / f"{STATION}_IEM_*.csv.gz"))):
        d = pd.read_csv(f)
        d = d[~d["metar"].str.contains("IEM_DS3505", na=False)]
        frames.append(pd.DataFrame({"obs_time": pd.to_datetime(d["valid"]).dt.tz_localize("UTC"),
                                    "raw": d["metar"].astype(str)}))
    if not frames:
        raise SystemExit("no reports in data/raw/live – run: python src/esenboga/download.py "
                         "iem-period --start YYYY-MM-DD --end YYYY-MM-DD")
    rep = pd.concat(frames).sort_values("obs_time").drop_duplicates("obs_time", keep="last")
    return rep.reset_index(drop=True)


def record_tafs() -> TafArchive:
    """TAFs of the 30-day AWC download made when the record was frozen (its window overlaps the
    fog season). Later downloads cover other periods and are ignored, so the result is reproducible."""
    end = pd.Timestamp(LIVE_END).tz_convert(None) + pd.Timedelta(days=2)
    files = [f for f in sorted(glob.glob(str(RAW_TAF / f"{STATION}_TAF_AWC_*.txt")))
             if pd.Timestamp(re.search(r"_(\d{8})\.txt$", f).group(1)) <= end]
    return TafArchive(read_ogimet_taf_file(Path(files[-1])) if files else [])


def scores_row(h, name, y, f, **extra) -> dict:
    ok = ~(np.isnan(f) | np.isnan(y))
    s = categorical_scores(y[ok].astype(int), f[ok] >= 0.5)
    return {"h": h, "forecast": name, "n": int(ok.sum()), "events": int(y[ok].sum()),
            "warnings": int((f[ok] >= 0.5).sum()), **{k: s[k] for k in KEYS}, **extra}


def evaluate(live: pd.DataFrame, vis: pd.Series, reports: pd.DataFrame, tafs: TafArchive):
    ver = live.dropna(subset=["observed"]).copy()
    ver["persistence"] = persistence(ver["issue_time"], vis)
    rows, taf_rows = [], []
    for h, g in ver.groupby("horizon"):
        h = int(h)
        y = g["observed"].to_numpy(float)
        fm = (g["prob"] >= g["threshold"]).to_numpy(float)
        days = g["issue_time"].dt.floor("D").astype("int64").to_numpy()
        idx = pd.DatetimeIndex(g["issue_time"])
        rows.append(scores_row(h, "lgbm", y, fm, Brier=brier(y, g["prob"].to_numpy())))
        refs = {"persistence": g["persistence"].to_numpy(float)}
        if h <= 2:                                  # the TREND forecasts the next 2 h
            tf = trend_forecasts(idx, h, reports=reports)
            refs["trend_prev"] = vis_to_event(tf["trend_vis_prev"])
            refs["trend_worst"] = vis_to_event(tf["trend_vis_worst"])
        for name, fr in refs.items():
            c = compare(y, fm, fr, days)
            rows.append(scores_row(h, name, y, fr, dCSI=c["dCSI"], dCSI_lo=c["dCSI_lo"],
                                   dCSI_hi=c["dCSI_hi"], n_pair=c["n"]))
        tf = taf_forecasts(idx, h, tafs)
        ok = tf["taf_vis_prev"].notna().to_numpy()
        if ok.any():
            window = {"first": idx[ok].min().isoformat(), "last": idx[ok].max().isoformat()}
            watch = (g["prob"] >= 0.5 * g["threshold"]).to_numpy(float)   # dashboard's watch level
            sub = {"lgbm": fm, "lgbm_watch": watch, "persistence": refs["persistence"],
                   "taf_prev": vis_to_event(tf["taf_vis_prev"]),
                   "taf_worst": vis_to_event(tf["taf_vis_worst"])}
            for name, f in sub.items():
                taf_rows.append(scores_row(h, name, y[ok], np.asarray(f, float)[ok], split="live",
                                           **window))
    return pd.DataFrame(rows), pd.DataFrame(taf_rows)


def episode_weather(eps: pd.DataFrame, reports: pd.DataFrame, vis: pd.Series) -> list[str]:
    """Present weather of the reports at the fog slots of each episode (FG, SN, ...)."""
    rep = reports.set_index("obs_time")["raw"]
    out = []
    for r in eps.itertuples():
        slots = vis.loc[r.onset:r.last_fog]
        slots = slots[slots < 1000].index
        wx = [parse_metar(rep[t], t.to_pydatetime()).wx for t in slots if t in rep.index]
        out.append(main_weather(wx))
    return out


def without(ver: pd.DataFrame, windows: list[tuple]) -> dict:
    """Scores per lead after removing the cases whose issue or valid time falls in ``windows``."""
    keep = np.ones(len(ver), bool)
    for a, b in windows:
        for col in ("issue_time", "valid_time"):
            keep &= ~((ver[col] >= a) & (ver[col] <= b)).to_numpy()
    out = {}
    for h, g in ver[keep].groupby("horizon"):
        y = g["observed"].to_numpy(float)
        fm = (g["prob"] >= g["threshold"]).to_numpy(float)
        fp = g["persistence"].to_numpy(float)
        ok = ~np.isnan(fp)
        out[int(h)] = {"n": int(ok.sum()), "events": int(y[ok].sum()),
                       "CSI_lgbm": categorical_scores(y[ok].astype(int), fm[ok] >= 0.5)["CSI"],
                       "CSI_persistence": categorical_scores(y[ok].astype(int), fp[ok] >= 0.5)["CSI"]}
    return out


def completeness(rec: pd.DataFrame) -> dict:
    live_t = pd.DatetimeIndex(rec.loc[rec["mode"] == "live", "issue_time"].unique())
    catch_t = pd.DatetimeIndex(rec.loc[rec["mode"] == "catchup", "issue_time"].unique())
    first = live_t.min()
    slots = pd.date_range(first, pd.Timestamp(LIVE_END) - pd.Timedelta(minutes=1), freq=GRID_FREQ)
    return {"first_issue": first.isoformat(), "last_issue": live_t.max().isoformat(),
            "live_end": LIVE_END, "days": round((pd.Timestamp(LIVE_END) - first).total_seconds() / 86400, 1),
            "slots": len(slots), "live_issues": int(slots.isin(live_t).sum()),
            "catchup_issues": int(slots.isin(catch_t).sum()),
            "missing_issues": int((~slots.isin(live_t.union(catch_t))).sum()),
            "live_forecasts": int((rec["mode"] == "live").sum()),
            "verified_live_forecasts": int(((rec["mode"] == "live") & rec["observed"].notna()).sum())}


# ============================================================================ figure
def _fmt_axis(ax, t0, t1, lang, step_h):
    ticks = pd.date_range(t0.ceil(f"{step_h}h"), t1, freq=f"{step_h}h")
    ax.set_xticks(ticks)
    lab = []
    for t in ticks:
        lab.append(f"{t.day} {MON[lang][t.month - 1]}" if t.hour == 0 or step_h >= 24 else f"{t:%H}:00")
    ax.set_xticklabels(lab)
    ax.set_xlim(t0, t1)


def _shade_fog(ax, vis, t0, t1):
    v = vis.loc[t0:t1]
    for t in v.index[(v < 1000).to_numpy()]:
        ax.axvspan(t - pd.Timedelta(minutes=15), t + pd.Timedelta(minutes=15), color="#d9d9d9", lw=0,
                   zorder=0)


def _vis_panel(ax, vis, rvr, t0, t1, lang, legend=False):
    v = vis.loc[t0:t1]
    r = rvr.loc[t0:t1]
    r = r[r < 2000]                                   # RVR is reported only in low visibility
    _shade_fog(ax, vis, t0, t1)
    ax.semilogy(v.index, v.clip(lower=60), color="k", lw=1.0, label=T(lang, "Visibility", "Görüş"))
    ax.scatter(r.index, r, s=6, color="#5f5f5f", zorder=3, lw=0, label="RVR")
    ax.axhline(1000, color="#5f5f5f", ls=(0, (4, 2)), lw=0.7)
    ax.set_ylim(60, 20000)
    ax.set_yticks([100, 1000, 10000])
    ax.set_yticklabels(["100", "1000", "10 000"])
    if legend:
        ax.legend(loc="lower left", fontsize=6, frameon=False, handlelength=1.4)


def _prob_panel(ax, live, vis, t0, t1, lang):
    _shade_fog(ax, vis, t0, t1)
    for h, (col, ls) in LEAD_STYLE.items():
        g = live[(live["horizon"] == h) & (live["valid_time"] >= t0) & (live["valid_time"] <= t1)]
        g = g.sort_values("valid_time")
        ax.plot(g["valid_time"], g["prob"], color=col, ls=ls, lw=1.1)
        w = g[g["prob"] >= g["threshold"]]
        ax.plot(w["valid_time"], w["prob"], "o", color=col, ms=2.6, mec="white", mew=0.4)
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.5, 1])


WX = {"FG": ("fog", "sis"), "SN": ("snow", "kar"), "RA": ("rain", "yağmur"), "DZ": ("drizzle", "çisenti"),
      "BR": ("mist", "pus")}


def _episode_label(rows: pd.DataFrame, lang: str) -> str:
    """'Episode 2 (fog, CAT III)', 'Episodes 4 (snow) and 5 (fog)' / '2 numaralı olay (sis, CAT III)',
    '4 ve 5 numaralı olaylar (kar ve sis)'."""
    k = 0 if lang == "en" else 1
    wx = [WX.get(r.weather, (r.weather, r.weather))[k] for r in rows.itertuples()]
    ids = [str(r.episode) for r in rows.itertuples()]
    if len(rows) == 1:
        tail = f"({wx[0]}, {rows['category'].iloc[0]})"
        return f"Episode {ids[0]} {tail}" if lang == "en" else f"{ids[0]} numaralı olay {tail}"
    if lang == "en":
        parts = [f"{e} ({w})" for e, w in zip(ids, wx)]
        return "Episodes " + ", ".join(parts[:-1]) + " and " + parts[-1]
    return (", ".join(ids[:-1]) + " ve " + ids[-1] + " numaralı olaylar ("
            + ", ".join(wx[:-1]) + " ve " + wx[-1] + ")")


def figure(live, vis, rvr, eps, lang):
    setup_style()
    fig = plt.figure(figsize=(PAGE_W, 4.0))
    outer = GridSpec(2, 1, height_ratios=[1.0, 2.05], hspace=0.38, figure=fig)
    zoom = GridSpecFromSubplotSpec(2, 2, subplot_spec=outer[1], height_ratios=[1, 0.9], hspace=0.1,
                                   wspace=0.16)
    t0, t1 = vis.index[0], pd.Timestamp(LIVE_END)
    ax = fig.add_subplot(outer[0])
    _vis_panel(ax, vis, rvr, t0, t1, lang)
    for r in eps.itertuples():
        ax.text(r.onset, 26000, str(r.episode), ha="center", va="bottom", fontsize=7, fontweight="bold")
    _fmt_axis(ax, t0, t1, lang, 24 * 7)
    ax.set_ylabel(T(lang, "Visibility (m)", "Görüş (m)"))
    ax.text(0.0, 1.2, T(lang, "(a) Real-time record and numbered low-visibility episodes (UTC)",
                        "(a) Gerçek zamanlı kayıt ve numaralı düşük görüş olayları (UTC)"),
            transform=ax.transAxes, fontsize=7.5)
    # zoom windows: the longest episode, and the last episode with its neighbours within 24 h
    longest = eps.loc[[eps["fog_slots"].idxmax()]]
    last = eps.iloc[-1]
    near = eps[eps["onset"] >= last["onset"] - pd.Timedelta(hours=24)]
    wins = [(longest["onset"].iloc[0] - pd.Timedelta(hours=10),
             longest["last_fog"].iloc[0] + pd.Timedelta(hours=4), longest),
            (near["onset"].min() - pd.Timedelta(hours=8), last["last_fog"] + pd.Timedelta(hours=4), near)]
    for col, (a, b, rows) in enumerate(wins):
        ax_v = fig.add_subplot(zoom[0, col])
        ax_p = fig.add_subplot(zoom[1, col], sharex=ax_v)
        _vis_panel(ax_v, vis, rvr, a, b, lang, legend=(col == 0))
        _prob_panel(ax_p, live, vis, a, b, lang)
        _fmt_axis(ax_p, a, b, lang, 6)
        plt.setp(ax_v.get_xticklabels(), visible=False)
        ax_v.text(0.0, 1.06, f"({'bc'[col]}) " + _episode_label(rows, lang), transform=ax_v.transAxes,
                  fontsize=7.5)
        if col == 0:
            ax_v.set_ylabel(T(lang, "Vis. / RVR (m)", "Görüş / RVR (m)"))
            ax_p.set_ylabel(T(lang, "P(fog)", "P(sis)"))
    handles = [Line2D([], [], color=c, ls=ls, lw=1.1, label=T(lang, f"issued {h} h before", f"{h} sa önceden"))
               for h, (c, ls) in LEAD_STYLE.items()]
    handles.append(Line2D([], [], color="#444444", marker="o", ls="none", ms=3,
                          label=T(lang, "warning (p ≥ τ)", "uyarı (p ≥ τ)")))
    handles.append(plt.Rectangle((0, 0), 1, 1, color="#d9d9d9",
                                 label=T(lang, "visibility < 1000 m", "görüş < 1000 m")))
    fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=6.5, frameon=False,
               bbox_to_anchor=(0.5, -0.04))
    return save(fig, "live_season", lang)


# ============================================================================ main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--refresh", action="store_true",
                    help="copy the newest record from the live-data branch before evaluating")
    args = ap.parse_args()
    if args.refresh:
        refresh_record()
    rec = load_record(RECORD, LIVE_END)
    live = rec[rec["mode"] == "live"]
    vis, rvr = observed(rec, "obs_vis"), observed(rec, "obs_rvr")
    vis, rvr = vis[vis.index < pd.Timestamp(LIVE_END)], rvr[rvr.index < pd.Timestamp(LIVE_END)]
    vis = vis[vis.index >= live["issue_time"].min()]
    rvr = rvr.reindex(vis.index)
    reports = load_reports()
    table, taf = evaluate(live, vis, reports, record_tafs())
    eps = episodes(vis, rvr, live)
    eps.insert(7, "weather", episode_weather(eps, reports, vis))
    info = completeness(rec)
    # sensitivity: the target counts any visibility below 1000 m; drop the episodes caused by
    # precipitation (not fog) together with the 2 h before and after them
    ver = live.dropna(subset=["observed"]).copy()
    ver["persistence"] = persistence(ver["issue_time"], vis)
    precip = [(r.onset - pd.Timedelta(hours=2), r.last_fog + pd.Timedelta(hours=2))
              for r in eps.itertuples() if r.weather in ("SN", "RA", "DZ")]
    info["precipitation_episodes"] = [int(r.episode) for r in eps.itertuples() if r.weather in ("SN", "RA", "DZ")]
    info["without_precipitation_episodes"] = without(ver, precip)
    info["fog_slots"] = int((vis < 1000).sum())
    info["observed_slots"] = int(vis.notna().sum())
    info["episodes"] = len(eps)
    table.to_csv(TABLES / "live_season.csv", index=False)
    taf.to_csv(TABLES / "live_taf.csv", index=False)
    out = eps.copy()
    for c in ("warned_leads", "watched_leads", "cleared_leads"):
        out[c] = out[c].map(lambda v: " ".join(map(str, v)))
    out.to_csv(TABLES / "live_episodes.csv", index=False)
    (TABLES / "live_season.json").write_text(json.dumps(info, indent=2))
    for lang in ("en", "tr"):
        figure(live, vis, rvr, eps, lang)
    pd.set_option("display.width", 200)
    print(json.dumps(info, indent=1))
    print(table.round(3).to_string(index=False))
    print(taf.round(3).to_string(index=False))
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
