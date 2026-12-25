"""Table specifications for the manuscript, generated directly from the result files.

Each builder returns {"title", "header": [[...]], "rows": [[...]], "widths", "notes",
"left_cols", "rules"}; cells may use the inline markup of build_paper (``**bold**``, ``$x$``).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from esenboga.config import HORIZONS, MODELS, PROCESSED, TABLES  # noqa: E402
from esenboga.labels import FEATURE_GROUPS  # noqa: E402

NAMES = {
    "en": {"lr": "Logistic regression", "knn": "Analog (k-NN)", "rf": "Random forest",
           "xgb": "XGBoost", "lgbm": "LightGBM", "cat": "CatBoost", "ebm": "EBM", "mlp": "MLP",
           "gru": "GRU", "lstm": "LSTM", "tcn": "TCN", "transformer": "Transformer",
           "ens": "Ensemble", "persistence": "Persistence", "expert_rule": "Forecaster's rule",
           "trend": "TREND (prevailing)", "lgbm_watch": "LightGBM (watch, τ/2)",
           "trend_prev": "TREND (prevailing)", "trend_worst": "TREND (worst case)",
           "taf_prev": "TAF (prevailing)", "taf_worst": "TAF (worst case)",
           "climatology": "Climatology"},
    "tr": {"lr": "Lojistik regresyon", "knn": "Analog (k-NN)", "rf": "Rastgele orman",
           "xgb": "XGBoost", "lgbm": "LightGBM", "cat": "CatBoost", "ebm": "EBM", "mlp": "MLP",
           "gru": "GRU", "lstm": "LSTM", "tcn": "TCN", "transformer": "Transformer",
           "ens": "Topluluk", "persistence": "Kalıcılık", "expert_rule": "Tahminci kuralı",
           "trend": "TREND (hâkim)", "lgbm_watch": "LightGBM (izleme, τ/2)",
           "trend_prev": "TREND (hâkim)", "trend_worst": "TREND (en kötü)",
           "taf_prev": "TAF (hâkim)", "taf_worst": "TAF (en kötü)",
           "climatology": "Klimatoloji"},
}
ML = ["lr", "knn", "rf", "xgb", "lgbm", "cat", "ebm", "mlp", "gru", "lstm", "tcn", "transformer",
      "ens"]


def champions() -> list[str]:
    """Best technique (lowest mean benchmark rank) of every family, best family first."""
    lb = pd.read_csv(TABLES / "benchmark_leaderboard.csv")
    ml = lb[lb.family != "reference"]
    rank = ml.groupby(["family", "model"]).mean_rank.mean().reset_index()
    best = rank.sort_values("mean_rank").groupby("family").head(1)
    return best.sort_values("mean_rank").model.tolist()


def leaders() -> list[str]:
    """The overall best model and the operational LightGBM."""
    return list(dict.fromkeys([champions()[0], "lgbm"]))


def L(lang, en, tr):
    return tr if lang == "tr" else en


def f(x, d=3):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    return f"{x:.{d}f}".replace("-", "−")


def num(x):
    return f"{int(x):,}".replace(",", " ")


def _bold_best(rows, cols, higher_better):
    """Bold the best numeric value of each listed column among ML/baseline rows."""
    for c, hb in zip(cols, higher_better):
        vals = []
        for r in rows:
            try:
                vals.append(float(r[c]))
            except (ValueError, TypeError):
                vals.append(np.nan)
        arr = np.array(vals)
        if np.all(np.isnan(arr)):
            continue
        best = np.nanmax(arr) if hb else np.nanmin(arr)
        for r, v in zip(rows, arr):
            if not np.isnan(v) and np.isclose(v, best):
                r[c] = f"**{r[c]}**"
    return rows


# ============================================================================ builders
def data_summary(lang):
    qc = json.loads((TABLES / "qc_log.json").read_text())
    grid = pd.read_parquet(PROCESSED / "grid.parquet", columns=["vis_m", "rvr_min_m"])
    obs = grid["vis_m"].notna()
    fog = (grid["vis_m"] < 1000) & obs
    f_ = fog.astype(int).to_numpy()
    starts = np.flatnonzero(np.diff(np.r_[0, f_]) == 1)
    ends = np.flatnonzero(np.diff(np.r_[f_, 0]) == -1)
    dur = (ends - starts + 1) / 2
    low = (grid["vis_m"] < 1500) & obs
    rows = [
        [L(lang, "Period (UTC)", "Dönem (UTC)"), "01/2005 – 10/2026"],
        [L(lang, "METAR / SPECI reports (after QC)", "METAR / SPECI rasadı (kalite kontrolü sonrası)"),
         f"{num(qc['by_type']['METAR'])} / {num(qc['by_type']['SPECI'])}"],
        [L(lang, "Sources: IEM / Ogimet (gap filling)", "Kaynak: IEM / Ogimet (boşluk dolgu)"),
         f"{num(qc['by_source']['IEM'])} / {num(qc['by_source']['OGIMET'])}"],
        [L(lang, "Reports removed / single values deleted", "Çıkarılan rasat / silinen tekil değer"),
         num(qc["reports_in"] - qc["reports_out"]) + " / " + num(sum(v for k, v in qc.items()
                                                                       if k.startswith(("range_", "spike_"))))],
        [L(lang, "30-min analysis slots (with observation)", "30 dk analiz dilimi (gözlemli)"),
         f"{num(len(grid))} ({100 * obs.mean():.1f}%)"],
        [L(lang, "Slots with VIS < 1000 m (rate)", "Görüş < 1000 m dilimleri (oran)"),
         f"{num(fog.sum())} ({100 * fog.sum() / obs.sum():.2f}%)"],
        [L(lang, "Fog episodes; median / P90 duration", "Sis olayı; medyan / P90 süre"),
         f"{len(dur)}; {np.median(dur):.1f} h / {np.percentile(dur, 90):.1f} h"
         if lang == "en" else f"{len(dur)}; {np.median(dur):.1f} sa / {np.percentile(dur, 90):.1f} sa"],
        [L(lang, "RVR reported when VIS < 1500 m", "Görüş < 1500 m iken RVR raporu"),
         f"{100 * grid['rvr_min_m'][low].notna().mean():.1f}%"],
        [L(lang, "Fog slots with RVR ≤ 350 m", "RVR ≤ 350 m olan sis dilimleri"),
         f"{100 * (grid['rvr_min_m'][fog].fillna(grid['vis_m'][fog]) <= 350).mean():.1f}%"],
    ]
    return {"title": L(lang, "Characteristics of the LTAC data set", "LTAC veri setinin özellikleri"),
            "header": [[L(lang, "Quantity", "Büyüklük"), L(lang, "Value", "Değer")]],
            "rows": rows, "widths": [2.3, 1.6], "left_cols": 1}


def literature(lang):
    """The studies closest to this one; every cell was checked in the cited source."""
    def row(ref, en, tr):
        name, *cells = L(lang, en, tr)
        return [f"{name} [@{ref}]" if ref else f"**{name}**", *cells]

    ns = L(lang, "not stated", "belirtilmemiş")
    other = [
        row("vislocky1997",
            ("Vislocky and Fritsch (1997)", "USA", "surrounding stations", "linear regression", "up to 6 h", "MOS"),
            ("Vislocky ve Fritsch (1997)", "ABD", "çevre istasyonlar", "doğrusal regresyon", "6 saate kadar", "MOS")),
        row("fabbian2007",
            ("Fabbian et al. (2007)", "Canberra, 44 years", "surface observations", "neural network", "3–18 h", "–"),
            ("Fabbian vd. (2007)", "Canberra, 44 yıl", "yer rasatları", "yapay sinir ağı", "3–18 sa", "–")),
        row("hansen2007",
            ("Hansen (2007)", "190 Canadian airports", "METAR, numerical model", "analog", "1–24 h", "persistence, TAF"),
            ("Hansen (2007)", "190 Kanada havalimanı", "METAR, sayısal model", "analog", "1–24 sa", "kalıcılık, TAF")),
        row("kneringer2019",
            ("Kneringer et al. (2019)", "Vienna, cold season", "surface observations", "ordered logistic regression",
             "0.5–2 h", "persistence, forecasters"),
            ("Kneringer vd. (2019)", "Viyana, soğuk mevsim", "yer rasatları", "sıralı lojistik regresyon",
             "0.5–2 sa", "kalıcılık, tahminciler")),
        row("dietz2019b",
            ("Dietz et al. (2019)", "Vienna", "observations, numerical models", "boosted trees", "1 h–14 days",
             "persistence, climatology, numerical models"),
            ("Dietz vd. (2019)", "Viyana", "rasatlar, sayısal modeller", "artırmalı ağaçlar", "1 sa–14 gün",
             "kalıcılık, klimatoloji, sayısal modeller")),
        row("bartok2022",
            ("Bartok et al. (2022)", "Poprad-Tatry", "observations, cameras", "SVM, decision trees, k-NN", "0.5 h",
             "climatology, TREND"),
            ("Bartok vd. (2022)", "Poprad-Tatry", "rasatlar, kameralar", "SVM, karar ağaçları, k-NN", "0.5 sa",
             "klimatoloji, TREND")),
        row("cerda2025b",
            ("Cerda Castillo (2025)", "11 airports, 2000–2024", "METAR", "XGBoost", "2, 3, 6 h", "TAF (4 airports)"),
            ("Cerda Castillo (2025)", "11 havalimanı, 2000–2024", "METAR", "XGBoost", "2, 3, 6 sa",
             "TAF (4 havalimanı)")),
    ]
    ltac = [
        row("akbayir2017",
            ("Akbayır (2017)", "67 Turkish airports, 2011–2016", "METAR/SPECI", "BayesNet and four classifiers", ns, "–"),
            ("Akbayır (2017)", "Türkiye'de 67 havalimanı, 2011–2016", "METAR/SPECI", "BayesNet ve dört sınıflandırıcı", ns, "–")),
        row("oguz2019",
            ("Oğuz and Pekin (2019)", "LTAC, 2013–2017", "METAR/SPECI", "neural network", ns, "–"),
            ("Oğuz ve Pekin (2019)", "LTAC, 2013–2017", "METAR/SPECI", "yapay sinir ağı", ns, "–")),
        row("akbayir2025",
            ("Akbayır (2025)", "all Turkish airports, 2015–2024", "METAR",
             "RF, XGBoost, LightGBM, CatBoost, TCN, ELM", ns, "–"),
            ("Akbayır (2025)", "Türkiye'deki tüm havalimanları, 2015–2024", "METAR",
             "RF, XGBoost, LightGBM, CatBoost, TCN, ELM", ns, "–")),
        row(None,
            ("This study", "LTAC, 2005–2026", "METAR/SPECI", "thirteen models", "1, 3, 6 h",
             "persistence, climatology, forecaster's rule, TREND, TAF"),
            ("Bu çalışma", "LTAC, 2005–2026", "METAR/SPECI", "on üç model", "1, 3, 6 sa",
             "kalıcılık, klimatoloji, tahminci kuralı, TREND, TAF")),
    ]
    return {"title": L(lang, "Studies closest to this paper", "Bu makaleye en yakın çalışmalar"),
            "header": [[L(lang, "Study", "Çalışma"), L(lang, "Site and period", "Yer ve dönem"),
                        L(lang, "Input", "Girdi"), L(lang, "Method", "Yöntem"),
                        L(lang, "Lead time", "Öngörü süresi"), L(lang, "Compared with", "Karşılaştırma ölçütü")]],
            "rows": other + ltac, "widths": [1.35, 1.3, 1.05, 1.35, 0.7, 1.25], "left_cols": 6,
            "rules": [len(other)],
            "notes": L(lang, "Rows below the line cover LTAC. A dash means that no reference forecast is reported. "
                             "SVM: support vector machine, ELM: extreme learning machine, MOS: model output statistics.",
                       "Çizginin altındaki satırlar LTAC'yi kapsar. Kısa çizgi, karşılaştırma tahmini verilmediğini "
                       "gösterir. SVM: destek vektör makinesi, ELM: aşırı öğrenme makinesi, MOS: model çıktı istatistikleri.")}


def splits(lang):
    targ = pd.read_parquet(PROCESSED / "targets.parquet", columns=["y_fog_0h"])
    from esenboga.data import split_labels
    s = split_labels(targ.index)
    rows = []
    names = {"train": L(lang, "Training", "Eğitim"), "val": L(lang, "Validation", "Doğrulama"),
             "test": L(lang, "Test", "Test"), "live": L(lang, "Operational", "Operasyonel")}
    periods = {"train": "01/2005–06/2019", "val": "07/2019–06/2022",
               "test": "07/2022–06/2026", "live": "07/2026–10/2026"}
    for k in ("train", "val", "test", "live"):
        y = targ["y_fog_0h"][s == k]
        rows.append([names[k], periods[k], num(y.notna().sum()), num(y.sum()),
                     f"{100 * y.mean():.2f}%"])
    return {"title": L(lang, "Chronological data partition", "Kronolojik veri bölümlemesi"),
            "header": [[L(lang, "Set", "Küme"), L(lang, "Period", "Dönem"),
                        L(lang, "Slots", "Dilim"), L(lang, "Fog", "Sis"), L(lang, "Rate", "Oran")]],
            "rows": rows, "widths": [1.0, 1.35, 0.8, 0.6, 0.6], "left_cols": 2}


def features(lang):
    rows = []
    desc = {
        "Current state / Anlık durum": L(lang, "VIS, RVR, T, Td, T−Td, RH, wind (u, v, calm, gust), QNH, ceiling, cloud base and cover, VV",
                                        "Görüş, RVR, T, Td, T−Td, BN, rüzgâr (u, v, sakin, hamle), QNH, tavan, bulut tabanı ve kapalılığı, VV"),
        "Present weather / Hadise": L(lang, "FG, MIFG/BCFG/PRFG, VCFG, FZFG, BR, HZ, DZ, RA, SN, recent precipitation",
                                      "FG, MIFG/BCFG/PRFG, VCFG, FZFG, BR, HZ, DZ, RA, SN, yakın zamanda yağış"),
        "Tendencies / Eğilimler": L(lang, "1/3/6-h changes of T, Td, T−Td, log VIS; RH, wind, QNH (3/12 h), ceiling",
                                    "T, Td, T−Td, log görüşün 1/3/6 sa değişimi; BN, rüzgâr, QNH (3/12 sa), tavan"),
        "Memory / Bellek": L(lang, "cooling since 12-h max, min T−Td, max RH, fog/mist/precip./snow fractions, hours since fog, SPECI age",
                             "12 sa maks.'tan soğuma, min T−Td, maks. BN, sis/pus/yağış/kar oranları, son sisten beri süre, SPECI yaşı"),
        "Calendar & sun / Takvim ve Güneş": L(lang, "hour and day of year (sin/cos), solar elevation, night, time to sunrise / since sunset, and at valid time",
                                              "günün saati ve yılın günü (sin/cos), Güneş yüksekliği, gece, gün doğumuna kalan / batımından beri süre; geçerlilik anında"),
    }
    for g, cols in FEATURE_GROUPS.items():
        name = g.split(" / ")[1] if lang == "tr" else g.split(" / ")[0]
        rows.append([name, str(len(cols)), desc[g]])
    return {"title": L(lang, "Feature groups (77 features)", "Öznitelik grupları (77 öznitelik)"),
            "header": [[L(lang, "Group", "Grup"), "n", L(lang, "Content", "İçerik")]],
            "rows": rows, "widths": [0.9, 0.25, 2.6], "left_cols": 3,
            "notes": L(lang, "T: temperature, Td: dew point, RH: relative humidity, VV: vertical visibility.",
                       "T: sıcaklık, Td: çiy noktası, BN: bağıl nem, VV: dikey görüş.")}


def main_results(lang, target="fog", split="test", season="all"):
    sc = pd.read_csv(TABLES / "scores_all.csv")
    sc = sc[(sc.target == target) & (sc.split == split) & (sc.season == season)]
    rows, rules = [], []
    cols = ["PR_AUC", "ROC_AUC", "Brier", "BSS", "POD", "FAR", "CSI", "HSS"]
    for h in HORIZONS:
        block = []
        d = sc[sc.h == h]
        for m in champions() + ["persistence", "expert_rule", "trend_prev", "trend_worst"]:
            r = d[d.model == m]
            if not len(r):
                continue
            r = r.iloc[0]
            is_ml = m in ML
            block.append({"h": f"{h} h" if lang == "en" else f"{h} sa", "m": NAMES[lang][m],
                          "PR_AUC": f(r.PR_AUC) if is_ml else "–",
                          "ROC_AUC": f(r.ROC_AUC) if is_ml else "–",
                          "Brier": f(r.Brier, 4), "BSS": f(r.BSS),
                          "POD": f(r.POD), "FAR": f(r.FAR), "CSI": f(r.CSI), "HSS": f(r.HSS)})
        block = _bold_best(block, cols, [True, True, False, True, True, False, True, True])
        for k, b in enumerate(block):
            rows.append([b["h"] if k == 0 else "", b["m"]] + [b[c] for c in cols])
        rules.append(len(rows))   # header row index offset handled in builder
    rules = [r for r in rules[:-1]]
    return {"title": L(lang, "Verification of the fog (VIS < 1000 m) forecasts on the test seasons 2022/23–2025/26",
                       "Sis (görüş < 1000 m) tahminlerinin 2022/23–2025/26 test sezonlarında doğrulanması"),
            "header": [[L(lang, "Lead", "Süre"), L(lang, "Forecast", "Tahmin"), "PR-AUC", "ROC-AUC",
                        "BS", "BSS", "POD", "FAR", "CSI", "HSS"]],
            "rows": rows, "widths": [0.45, 1.45, 0.62, 0.62, 0.62, 0.58, 0.55, 0.55, 0.55, 0.55],
            "left_cols": 2, "rules": rules,
            "notes": L(lang, "BS: Brier score; BSS relative to the month–hour climatology of the training period. "
                             "Categorical scores use the validation-optimal (maximum-CSI) threshold. Best value per lead time in bold. "
                             "TREND is only defined up to 2 h.",
                       "BS: Brier skoru; BSS, eğitim döneminin ay–saat klimatolojisine göredir. Kategorik skorlar doğrulama "
                       "kümesinde CSI'yı en büyükleyen eşikle hesaplanmıştır. Her öngörü süresindeki en iyi değer kalın yazılmıştır. "
                       "TREND yalnızca 2 saate kadar tanımlıdır.")}


def bootstrap_ci(lang):
    bs = pd.read_csv(TABLES / "bootstrap_test.csv")
    pt = pd.read_csv(TABLES / "paired_tests.csv")
    sc = pd.read_csv(TABLES / "scores_all.csv")
    rows = []
    for h in HORIZONS:
        shown = False
        for m in leaders() + ["persistence", "expert_rule"]:
            b = bs[(bs.target == "fog") & (bs.h == h) & (bs.model == m)]
            s = sc[(sc.target == "fog") & (sc.h == h) & (sc.model == m) & (sc.split == "test") & (sc.season == "all")]
            if not len(b) or not len(s):
                continue
            b, s = b.iloc[0], s.iloc[0]
            sig = ""
            if m not in ("persistence", "expert_rule"):
                p = pt[(pt.target == "fog") & (pt.h == h) & (pt.model == m) & (pt.vs == "persistence") & (pt.metric == "CSI")]
                if len(p) and bool(p.significant.iloc[0]):
                    sig = "*" if p.diff_mean.iloc[0] > 0 else "−"
            rows.append([("" if shown else (f"{h} h" if lang == "en" else f"{h} sa")), NAMES[lang][m],
                         f"{f(s.CSI, 2)}{sig} [{f(b.CSI_lo, 2)}, {f(b.CSI_hi, 2)}]",
                         f"{f(s.HSS, 2)} [{f(b.HSS_lo, 2)}, {f(b.HSS_hi, 2)}]",
                         (f"{f(s.PR_AUC, 2)} [{f(b.PR_AUC_lo, 2)}, {f(b.PR_AUC_hi, 2)}]" if m in ML else "–")])
            shown = True
    return {"title": L(lang, "95% day-block bootstrap confidence intervals (test seasons)",
                       "%95 gün-blok bootstrap güven aralıkları (test sezonları)"),
            "header": [[L(lang, "Lead", "Süre"), L(lang, "Forecast", "Tahmin"), "CSI", "HSS", "PR-AUC"]],
            "rows": rows, "widths": [0.34, 0.8, 0.82, 0.75, 0.75], "left_cols": 2,
            "notes": L(lang, "* CSI significantly higher than persistence (paired bootstrap, 2000 resamples of days).",
                       "* CSI kalıcılıktan anlamlı olarak yüksek (eşleştirilmiş bootstrap, günlerin 2000 yeniden örneklemesi).")}


def trend_table(lang):
    tr = pd.read_csv(TABLES / "trend_comparison.csv")
    tr = tr[(tr.split == "test")]
    rows = []
    for h in sorted(tr.h.unique()):
        block = []
        for m in leaders() + ["persistence", "trend_prev", "trend_worst"]:
            r = tr[(tr.h == h) & (tr.forecast == m)]
            if not len(r):
                continue
            r = r.iloc[0]
            block.append({"h": f"{h} h" if lang == "en" else f"{h} sa", "m": NAMES[lang][m],
                          "POD": f(r.POD), "FAR": f(r.FAR), "CSI": f(r.CSI), "HSS": f(r.HSS)})
        block = _bold_best(block, ["POD", "FAR", "CSI", "HSS"], [True, False, True, True])
        for k, b in enumerate(block):
            rows.append([b["h"] if k == 0 else "", b["m"], b["POD"], b["FAR"], b["CSI"], b["HSS"]])
    n = int(tr.n.iloc[0]) if len(tr) else 0
    ev = int(tr.events.iloc[0]) if len(tr) else 0
    return {"title": L(lang, "ML versus the METAR TREND forecast on identical test cases",
                       "Aynı test örneklerinde ML ile METAR TREND tahmininin karşılaştırılması"),
            "header": [[L(lang, "Lead", "Süre"), L(lang, "Forecast", "Tahmin"), "POD", "FAR", "CSI", "HSS"]],
            "rows": rows, "widths": [0.4, 1.3, 0.55, 0.55, 0.55, 0.55], "left_cols": 2,
            "notes": L(lang, f"{num(n)} forecasts with a decodable TREND ({num(ev)} fog cases at 1 h).",
                       f"Çözümlenebilir TREND içeren {num(n)} tahmin (1 sa için {num(ev)} sis durumu).")}


def taf_table(lang):
    live_p = TABLES / "live_taf.csv"          # real-time record inside the newest AWC window (fog season)
    p = live_p if live_p.exists() and live_p.stat().st_size > 5 else TABLES / "taf_comparison.csv"
    tf = pd.read_csv(p) if p.exists() and p.stat().st_size > 5 else pd.DataFrame()
    rows = []
    if len(tf):
        for h in [h for h in sorted(tf.h.unique()) if h in HORIZONS]:
            d = tf[tf.h == h]
            part = "test" if (d.split == "test").any() else "live"
            d = d[d.split == part]
            block = []
            for m in leaders() + ["lgbm_watch", "persistence", "taf_prev", "taf_worst"]:
                r = d[d.forecast == m]
                if len(r):
                    r = r.iloc[0]
                    block.append({"h": f"{h} h" if lang == "en" else f"{h} sa", "m": NAMES[lang][m],
                                  "n": num(r.n), "e": num(r.events), "POD": f(r.POD), "FAR": f(r.FAR),
                                  "CSI": f(r.CSI)})
            block = _bold_best(block, ["POD", "FAR", "CSI"], [True, False, True])
            for k, b in enumerate(block):
                rows.append([b["h"] if k == 0 else "", b["m"], b["n"], b["e"], b["POD"], b["FAR"], b["CSI"]])
    window = ""
    if "first" in tf and len(tf):
        a, b = pd.Timestamp(tf["first"].min()), pd.Timestamp(tf["last"].max())
        window = (f", {a.day} {MON[lang][a.month - 1]}–{b.day} {MON[lang][b.month - 1]} {b.year}")
    return {"title": L(lang, f"Real-time LightGBM versus the official TAF{window}",
                       f"Gerçek zamanlı LightGBM ile resmî TAF'ın karşılaştırılması{window}"),
            "header": [[L(lang, "Lead", "Süre"), L(lang, "Forecast", "Tahmin"), "n", L(lang, "Fog", "Sis"),
                        "POD", "FAR", "CSI"]],
            "rows": rows or [["–", L(lang, "no TAF data", "TAF verisi yok"), "", "", "", "", ""]],
            "widths": [0.4, 1.2, 0.5, 0.4, 0.5, 0.5, 0.5], "left_cols": 2,
            "notes": L(lang, "TAF in force at the issue time t (issued before t). Prevailing: base, FM and completed "
                             "BECMG conditions; worst case: also the lower end of BECMG changes in progress and of "
                             "TEMPO/PROB groups.",
                       "t tahmin anında yürürlükte olan (t'den önce yayımlanmış) TAF. Hâkim: ana koşullar, FM ve "
                       "tamamlanmış BECMG değişiklikleri; en kötü durum: ayrıca süren BECMG değişikliklerinin ve "
                       "TEMPO/PROB gruplarının alt sınırı.")}


SHORT = {"en": {"lr": "LR", "rf": "RF", "xgb": "XGBoost", "lgbm": "LightGBM", "gru": "GRU",
                "lstm": "LSTM", "persistence": "Persistence"},
         "tr": {"lr": "LR", "rf": "RF", "xgb": "XGBoost", "lgbm": "LightGBM", "gru": "GRU",
                "lstm": "LSTM", "persistence": "Kalıcılık"}}


def rvr_table(lang):
    rv = pd.read_csv(TABLES / "rvr_multiclass.csv")
    rv = rv[rv.split == "test"]
    rows, cols = [], ["RPSS", "macro_F1", "HSS_multi", "CSI_ge1", "CSI_ge2"]
    for h in HORIZONS:
        block = []
        for m in champions() + ["persistence"]:
            r = rv[(rv.h == h) & (rv.model == m)]
            if not len(r):
                continue
            r = r.iloc[0]
            block.append({"h": f"{h} h" if lang == "en" else f"{h} sa", "m": SHORT[lang].get(m, NAMES[lang][m]),
                          **{c: f(r[c]) for c in cols}})
        block = _bold_best(block, cols, [True, True, True, True, True])
        for k, b in enumerate(block):
            rows.append([b["h"] if k == 0 else "", b["m"]] + [b[c] for c in cols])
    return {"title": L(lang, "ILS-category (RVR) forecasts on the test seasons",
                       "Test sezonlarında ILS kategorisi (RVR) tahminleri"),
            "header": [[L(lang, "Lead", "Süre"), L(lang, "Forecast", "Tahmin"), "RPSS",
                        "Macro-F1", "HSS$_{3}$", "CSI$_{≥II}$", "CSI$_{III}$"]],
            "rows": rows, "widths": [0.34, 0.74, 0.47, 0.52, 0.45, 0.48, 0.45], "left_cols": 2,
            "notes": L(lang, "RPSS relative to the month–hour class climatology; HSS$_{3}$: three-category Heidke score. "
                             "CSI$_{≥II}$: RVR < 550 m (CAT II or worse); CSI$_{III}$: RVR < 350 m. "
                             "LR: logistic regression.",
                       "RPSS, ay–saat sınıf klimatolojisine görelidir; HSS$_{3}$: üç kategorili Heidke skoru. "
                       "CSI$_{≥II}$: RVR < 550 m (CAT II veya daha kötü); CSI$_{III}$: RVR < 350 m. "
                       "LR: lojistik regresyon.")}


def imbalance(lang):
    d = pd.read_csv(TABLES / "imbalance_ablation.csv")
    strat = {"none": L(lang, "none", "yok"), "weighting": L(lang, "class weights", "sınıf ağırlığı"),
             "smote": "SMOTE", "undersampling": L(lang, "undersampling", "alt örnekleme")}
    rows = []
    for model in ("lr", "lgbm"):
        for s in ("none", "weighting", "smote", "undersampling"):
            raw_v = d[(d.model == model) & (d.strategy == s) & (~d.calibrated) & (d.split == "val")].iloc[0]
            cal_v = d[(d.model == model) & (d.strategy == s) & (d.calibrated) & (d.split == "val")].iloc[0]
            cal_t = d[(d.model == model) & (d.strategy == s) & (d.calibrated) & (d.split == "test")].iloc[0]
            rows.append([NAMES[lang][model] if s == "none" else "", strat[s], f(raw_v.PR_AUC),
                         f(raw_v.Brier, 4), f(cal_v.Brier, 4), f(cal_t.PR_AUC), f(cal_t.CSI)])
    return {"title": L(lang, "Class-imbalance strategies (fog, 3 h)", "Sınıf dengesizliği stratejileri (sis, 3 sa)"),
            "header": [[L(lang, "Model", "Model"), L(lang, "Strategy", "Strateji"), "PR-AUC$_{v}$",
                        "BS$_{v}$ raw" if lang == "en" else "BS$_{v}$ ham", "BS$_{v}$ cal." if lang == "en" else "BS$_{v}$ kal.",
                        "PR-AUC$_{t}$", "CSI$_{t}$"]],
            "rows": rows, "widths": [0.8, 0.9, 0.6, 0.6, 0.6, 0.6, 0.5], "left_cols": 2, "rules": [4],
            "notes": L(lang, "v: validation, t: test. Calibration (none/Platt/isotonic) selected by leave-one-season-out CV.",
                       "v: doğrulama, t: test. Kalibrasyon (yok/Platt/izotonik) bir-sezon-dışarıda çapraz doğrulamayla seçilmiştir.")}


def per_season(lang):
    d = pd.read_csv(TABLES / "per_season.csv")
    d = d[(d.target == "fog") & (d.h == 3)]
    lead = leaders()
    rows = [[r["season"], num(r["events"])] + [f(r[f"{m}_CSI"]) for m in lead]
            + [f(r.get("expert_rule_CSI", np.nan)), f(r["persistence_CSI"]), f(r[f"{lead[0]}_PRAUC"])]
            for _, r in d.iterrows()]
    short = {"en": {"persistence": "persist.", "expert_rule": "rule"},
             "tr": {"persistence": "kalıcılık", "expert_rule": "kural"}}[lang]
    return {"title": L(lang, "Season-by-season skill at 3 h (test)", "3 sa için sezon bazında beceri (test)"),
            "header": [[L(lang, "Season", "Sezon"), L(lang, "Fog slots", "Sis dilimi")]
                       + [f"CSI {NAMES[lang][m]}" for m in lead]
                       + [f"CSI {short['expert_rule']}", f"CSI {short['persistence']}",
                          f"PR-AUC {NAMES[lang][lead[0]]}"]],
            "rows": rows, "widths": [0.6, 0.5] + [0.65] * len(lead) + [0.5, 0.6, 0.7], "left_cols": 1}


# k selected on validation; the analog models hold the training archive and are not kept in Git
ANALOG_K = {1: 200, 3: 200, 6: 200}


def hyperparams(lang):
    tuned = json.loads((MODELS / "tuned_params.json").read_text())
    rows = []
    for key in sorted(tuned):
        model, h = key.split("_")
        p = tuned[key]
        if model == "lgbm":
            s = (f"η={p['learning_rate']:.3f}, leaves={p['num_leaves']}, min_child={p['min_child_samples']}, "
                 f"ff={p['feature_fraction']:.2f}, bf={p['bagging_fraction']:.2f}, λ₂={p['lambda_l2']:.3g}")
        elif model == "cat":
            s = (f"η={p['learning_rate']:.3f}, depth={p['depth']}, l2={p['l2_leaf_reg']:.2f}, "
                 f"random strength={p['random_strength']:.2f}, bagging T={p['bagging_temperature']:.2f}")
        else:
            s = (f"η={p['learning_rate']:.3f}, depth={p['max_depth']}, mcw={p['min_child_weight']:.1f}, "
                 f"subsample={p['subsample']:.2f}, colsample={p['colsample_bytree']:.2f}, λ={p['reg_lambda']:.3g}")
        rows.append([NAMES[lang][model], h.replace("h", " h" if lang == "en" else " sa"), s])
    import joblib  # model files are produced by our own training scripts
    for m in ("knn", "ebm", "mlp"):
        cfg = []
        for h in HORIZONS:
            pth = MODELS / f"tab_{m}_fog_{h}h.joblib"
            if m == "knn" and not pth.exists():
                cfg.append(f"{h}: k={ANALOG_K[h]}")
            elif pth.exists():
                p = joblib.load(pth).params
                cfg.append(f"{h}: k={p['k']}" if m == "knn" else
                           f"{h}: interactions={p['interactions']}, η={p['learning_rate']}" if m == "ebm" else
                           f"{h}: {p['layers']}×{p['hidden']}, dropout={p['dropout']}, lr={p['lr']:g}")
        if cfg:
            rows.append([NAMES[lang][m], "1/3/6", "; ".join(cfg)])
    for cell in ("gru", "lstm", "tcn", "transformer"):
        pth = MODELS / f"deep_{cell}.joblib"
        if pth.exists():
            c = joblib.load(pth)["config"]
            rows.append([NAMES[lang][cell], "1/3/6", f"hidden={c['hidden']}, layers=2, dropout={c['dropout']}, "
                                                     f"lr={c['lr']:g}, wd={c['weight_decay']:g}, seq=24×30 min"])
    return {"title": L(lang, "Selected hyperparameters", "Seçilen hiperparametreler"),
            "header": [[L(lang, "Model", "Model"), L(lang, "Lead", "Süre"), L(lang, "Setting", "Ayar")]],
            "rows": rows, "widths": [0.7, 0.45, 2.8], "left_cols": 3}


MON = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       "tr": ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]}
MONTH = {"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
                "October", "November", "December"],
         "tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
                "Kasım", "Aralık"]}


def _lead(h, lang):
    return f"{h} h" if lang == "en" else f"{h} sa"


def _signed(x, d=2):
    if x is None or pd.isna(x):
        return "–"
    return ("−" if x < 0 else "+") + f"{abs(x):.{d}f}"


def _delta(r, lang, d=2):
    """CSI difference with its 95 % interval, e.g. +0.09 [−0.05, +0.21]."""
    if pd.isna(r.dCSI):
        return "–"
    sep = ";" if lang == "tr" else ","
    return f"{_signed(r.dCSI, d)} [{_signed(r.dCSI_lo, d)}{sep} {_signed(r.dCSI_hi, d)}]"


def _date(t, lang, time=False):
    t = pd.Timestamp(t)
    out = f"{t.day} {MONTH[lang][t.month - 1]} {t.year}"
    return out + (f" {t:%H:%M} UTC" if time else "")


def live(lang):
    p = TABLES / "live_season.csv"
    if not p.exists():
        return {"title": "–", "header": [["–"]], "rows": [["–"]]}
    d = pd.read_csv(p)
    info = json.loads((TABLES / "live_season.json").read_text())
    rows = []
    for h in sorted(d.h.unique()):
        block = []
        for m in ("lgbm", "persistence", "trend_prev"):
            r = d[(d.h == h) & (d.forecast == m)]
            if not len(r):
                continue
            r = r.iloc[0]
            block.append({"m": NAMES[lang][m], "POD": f(r.POD), "FAR": f(r.FAR), "CSI": f(r.CSI),
                          "d": "–" if m == "lgbm" else _delta(r, lang)})
        block = _bold_best(block, ["POD", "FAR", "CSI"], [True, False, True])
        for k, b in enumerate(block):
            rows.append([_lead(h, lang) if k == 0 else "", b["m"], b["POD"], b["FAR"], b["CSI"], b["d"]])
    m = d[d.forecast == "lgbm"]
    first, last = pd.Timestamp(info["first_issue"]), pd.Timestamp(info["last_issue"])
    return {"title": L(lang, f"Real-time verification of the deployed LightGBM, {first.day} {MONTH['en'][first.month - 1]}"
                             f"–{last.day} {MONTH['en'][last.month - 1]} {last.year}",
                       f"Hizmetteki LightGBM'in gerçek zamanlı doğrulaması, {first.day} {MONTH['tr'][first.month - 1]}"
                       f"–{last.day} {MONTH['tr'][last.month - 1]} {last.year}"),
            "header": [[L(lang, "Lead", "Süre"), L(lang, "Forecast", "Tahmin"), "POD", "FAR", "CSI",
                        L(lang, "ΔCSI [95% CI]", "ΔCSI [%95 GA]")]],
            "rows": rows, "widths": [0.34, 0.95, 0.42, 0.42, 0.42, 0.95], "left_cols": 2,
            "notes": L(lang,
                       f"LightGBM forecasts issued in real time from {_date(first, 'en', True)} to "
                       f"{_date(last, 'en', True)} and verified automatically against the METARs observed later "
                       f"({num(m.n.min())}–{num(m.n.max())} cases per lead time; {info['fog_slots']} half-hourly "
                       f"observations below 1000 m in {info['episodes']} episodes). TREND: prevailing reading of the "
                       "2-h METAR TREND (1–2 h only). ΔCSI: LightGBM minus the reference on identical cases, with "
                       "day-block bootstrap 95% intervals.",
                       f"{_date(first, 'tr', True)} ile {_date(last, 'tr', True)} arasında gerçek zamanlı yayımlanan "
                       "ve sonradan gözlenen METAR'larla otomatik doğrulanan LightGBM tahminleri (öngörü süresi başına "
                       f"{num(m.n.min())}–{num(m.n.max())} durum; {info['episodes']} olayda 1000 m'nin altında "
                       f"{info['fog_slots']} yarım saatlik gözlem). TREND: 2 saatlik METAR TREND tahmininin hâkim "
                       "okuması (yalnızca 1–2 sa). ΔCSI: aynı durumlarda LightGBM eksi referans; köşeli parantezde "
                       "gün-blok bootstrap %95 güven aralığı (GA).")}


def _leads(v, lang):
    """'1 3 4 5 6' -> '1, 3–6' (runs of consecutive lead times as ranges)."""
    if not isinstance(v, str) or not v.strip():
        return "–"
    hs, out, k = sorted(int(x) for x in v.split()), [], 0
    while k < len(hs):
        e = k
        while e + 1 < len(hs) and hs[e + 1] == hs[e] + 1:
            e += 1
        out.append(str(hs[k]) if e == k else f"{hs[k]}–{hs[e]}")
        k = e + 1
    return ", ".join(out)


def live_episodes(lang):
    p = TABLES / "live_episodes.csv"
    if not p.exists():
        return {"title": "–", "header": [["–"]], "rows": [["–"]]}
    e = pd.read_csv(p, parse_dates=["onset", "last_fog"], dtype={"warned_leads": str, "watched_leads": str})
    rows = []
    for r in e.itertuples():
        t = r.onset
        rvr = num(r.min_rvr) if r.min_rvr < 2000 else "–"
        rows.append([str(r.episode), f"{t.day} {MON[lang][t.month - 1]} {t:%H:%M}", f(r.span_h, 1), r.weather,
                     f"{num(r.min_vis)} / {rvr}", r.category, _leads(r.warned_leads, lang),
                     _leads(r.watched_leads, lang), f"{r.hits_1h}/{r.forecasts_1h}"])
    return {"title": L(lang, "Low-visibility episodes in the real-time record",
                       "Gerçek zamanlı kayıttaki düşük görüş olayları"),
            "header": [["#", L(lang, "Onset (UTC)", "Başlangıç (UTC)"), L(lang, "Span (h)", "Süre (sa)"),
                        L(lang, "Wx", "Hava"), L(lang, "Min. VIS / RVR (m)", "Görüş / RVR (m)"), "ILS",
                        L(lang, "Warn. (h)", "Uyarı (sa)"), L(lang, "Watch (h)", "İzleme (sa)"),
                        L(lang, "1-h hits", "1 sa isabet")]],
            "rows": rows, "widths": [0.15, 0.66, 0.33, 0.33, 0.55, 0.45, 0.37, 0.37, 0.36], "left_cols": 2,
            "notes": L(lang, "Onset: visibility below 1000 m after at least 2 h above it. Wx: present weather in "
                             "the reports (FG fog, SN snow). Warn./watch: lead times (hours before the onset) whose forecast "
                             "valid at the onset reached the threshold τ (warning) or τ/2 (watch). 1-h hits: low-visibility "
                             "observations of the episode forecast 1 h ahead.",
                       "Başlangıç: en az 2 saat 1000 m'nin üzerinde kalan görüşün bu değerin altına inmesi. Görüş / RVR: olaydaki en düşük değerler. Hava: "
                       "rasatlardaki hava olayı (FG sis, SN kar). Uyarı/izleme: başlangıç anı için yayımlanan tahmini τ "
                       "eşiğine (uyarı) veya τ/2'ye (izleme) ulaşan öngörü süreleri (başlangıçtan kaç saat önce). 1 sa isabet: olaydaki düşük görüş "
                       "gözlemlerinden 1 saat önceden doğru tahmin edilenler.")}


FAMILY = {"en": {"linear": "linear", "analog": "analog", "trees": "trees", "glass-box": "additive",
                 "neural": "neural", "ensemble": "ensemble", "reference": "reference"},
          "tr": {"linear": "doğrusal", "analog": "analog", "trees": "ağaç", "glass-box": "toplamsal",
                 "neural": "sinir ağı", "ensemble": "topluluk", "reference": "referans"}}


def benchmark(lang):
    """Leaderboard of the thirteen models (test seasons, fog), best first."""
    lb = pd.read_csv(TABLES / "benchmark_leaderboard.csv")
    pw = pd.read_csv(TABLES / "benchmark_pairwise.csv")
    ml = lb[lb.family != "reference"]
    order = ml.groupby("model").mean_rank.mean().sort_values().index.tolist()
    refs = [r for r in ("trend", "expert_rule", "persistence") if r in set(lb.model)]
    rows = []
    for m in order + refs:
        d = lb[lb.model == m].set_index("h")
        row = {"m": NAMES[lang][m], "fam": FAMILY[lang][d.family.iloc[0]]}
        for h in HORIZONS:
            for metric in ("PR_AUC", "CSI"):
                v = d[metric].get(h, np.nan)
                worse = pw[(pw.h == h) & (pw.model == m) & (pw.metric == metric) & pw.significant
                           & (pw.diff_mean < 0)]
                row[f"{metric}{h}"] = f(v) + ("†" if len(worse) else "") if m in order else (
                    "–" if metric == "PR_AUC" else f(v))
        row["rank"] = f(ml[ml.model == m].mean_rank.mean(), 1) if m in order else "–"
        rows.append(row)
    cols = [f"{metric}{h}" for metric in ("PR_AUC", "CSI") for h in HORIZONS]
    for c in cols:                       # bold the best model(s) of each column
        vals = np.array([float(r[c].rstrip("†")) if r[c] != "–" else np.nan for r in rows[:len(order)]])
        for k in np.flatnonzero(np.isclose(vals, np.nanmax(vals))):
            rows[k][c] = f"**{rows[k][c]}**"
    hl = "h" if lang == "en" else "sa"
    return {"title": L(lang, "The thirteen models on the test seasons 2022/23–2025/26 (fog, VIS < 1000 m)",
                       "On üç modelin 2022/23–2025/26 test sezonlarındaki sonuçları (sis, görüş < 1000 m)"),
            "header": [["Model", L(lang, "Family", "Aile")]
                       + [f"PR-AUC {h} {hl}" for h in HORIZONS] + [f"CSI {h} {hl}" for h in HORIZONS]
                       + [L(lang, "Mean rank", "Ort. sıra")]],
            "rows": [[r["m"], r["fam"]] + [r[c] for c in cols] + [r["rank"]] for r in rows],
            "widths": [1.15, 0.75, 0.6, 0.6, 0.6, 0.55, 0.55, 0.55, 0.6], "left_cols": 2,
            "rules": [len(order)],
            "notes": L(lang, "Rows sorted by the mean rank over PR-AUC, BSS, CSI, HSS and SEDI at 1, 3 and 6 h. Best "
                             "model per column in bold; † significantly worse than the best model of that lead "
                             "time (paired day-block bootstrap, 1000 resamples, Holm-adjusted p < 0.05). Reference "
                             "forecasts are deterministic, so PR-AUC is not defined; TREND only up to 2 h.",
                       "Satırlar 1, 3 ve 6 saatte PR-AUC, BSS, CSI, HSS ve SEDI üzerindeki ortalama sıraya göre "
                       "dizilmiştir. Her sütunun en iyi modeli kalın yazılmıştır. † işareti, o öngörü süresinin en iyi "
                       "modelinden anlamlı olarak kötü olanları gösterir (eşleştirilmiş gün-blok bootstrap, 1000 yineleme, "
                       "Holm düzeltmeli p < 0,05). Referans tahminler olasılık vermediğinden PR-AUC'leri yoktur, TREND de "
                       "2 saatle sınırlıdır.")}


def cost(lang):
    """Computational cost and explainability of the models."""
    c = pd.read_csv(TABLES / "benchmark_cost.csv")
    expl_tr = {"coefficients (built in)": "katsayılar (yapısında)",
               "the past analog cases (built in)": "benzer geçmiş durumlar (yapısında)",
               "per-feature shape functions (built in)": "öznitelik şekil fonksiyonları (yapısında)",
               "SHAP (post hoc)": "SHAP (sonradan)", "post hoc only": "yalnız sonradan",
               "via its members": "üyeleri üzerinden"}
    rows = []
    for r in c.itertuples():
        pred = getattr(r, "predict_ms_per_10k", np.nan)
        rows.append([NAMES[lang][r.model], f(r.fit_s, 0) if pd.notna(r.fit_s) else "–",
                     f(pred, 0) if pd.notna(pred) else "–", f(r.size_mb, 1),
                     r.explanation if lang == "en" else expl_tr.get(r.explanation, r.explanation)])
    return {"title": L(lang, "Computational cost and explainability", "Hesaplama maliyeti ve açıklanabilirlik"),
            "header": [["Model", L(lang, "Fit (s)", "Eğitim (sn)"),
                        L(lang, "Predict (ms/10k)", "Tahmin (ms/10 bin)"), L(lang, "Size (MB)", "Boyut (MB)"),
                        L(lang, "Explanation", "Açıklama")]],
            "rows": rows, "widths": [1.0, 0.55, 0.7, 0.55, 1.6], "left_cols": 1,
            "notes": L(lang, "Fit: one fit of the selected configuration (fog, 3 h; the sequence networks fit all nine "
                             "tasks at once) on a laptop with an 8-GB GPU; the hyperparameter search is not included. "
                             "Predict: 10 000 test rows on the same machine.",
                       "Eğitim: seçilen yapılandırmanın tek eğitimi (sis, 3 sa; dizi ağları dokuz görevi birlikte "
                       "eğitir), 8 GB grafik işlemcili bir dizüstü bilgisayarda; hiperparametre araması dahil değildir. "
                       "Tahmin: aynı bilgisayarda 10 000 test satırı.")}


BUILDERS = {"literature": literature, "data_summary": data_summary, "splits": splits, "features": features,
            "main_results": main_results, "bootstrap_ci": bootstrap_ci, "trend": trend_table,
            "taf": taf_table, "rvr": rvr_table, "imbalance": imbalance, "per_season": per_season,
            "hyperparams": hyperparams, "live": live, "live_episodes": live_episodes,
            "benchmark": benchmark, "cost": cost}


def build(key: str, lang: str) -> dict:
    return BUILDERS[key](lang)
