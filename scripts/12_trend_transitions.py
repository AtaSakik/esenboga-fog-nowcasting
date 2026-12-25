"""Step 12 – does a forecast see the change coming? Transitions within one hour (test seasons).

Persistence scores well at 1 h because most half-hours look like the previous ones. The cases
that matter are the others: no fog now but fog one hour later (formation) and fog now but none
one hour later (clearing). This step counts how many of them the METAR TREND, LightGBM and
persistence forecast at 1 h, on the test cases of the TREND comparison (05_evaluate.py).

Output: results/tables/trend_transitions.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from esenboga.baselines import trend_forecasts, vis_to_event  # noqa: E402
from esenboga.config import MODELS, PROCESSED, TABLES, VIS_FOG_M  # noqa: E402
from esenboga.data import split_labels  # noqa: E402
from esenboga.features import feature_matrix  # noqa: E402

H = 1


def main() -> None:
    grid = pd.read_parquet(PROCESSED / "grid.parquet")
    test = np.asarray(split_labels(grid.index)) == "test"
    now = grid["vis_m"]
    later = now.shift(-2 * H)                       # observation at t + 1 h (two grid steps)
    use = test & (now.notna() & later.notna()).to_numpy()

    model = joblib.load(MODELS / f"tab_lgbm_fog_{H}h.joblib")
    prob = model.predict(feature_matrix(grid, H)[use])
    trend = trend_forecasts(grid.index[use], H)
    fog_now = (now[use] < VIS_FOG_M).to_numpy()
    fog_later = (later[use] < VIS_FOG_M).to_numpy()
    forecasts = {
        "lgbm": prob >= model.threshold,
        "trend_prev": vis_to_event(trend["trend_vis_prev"]) == 1,
        "trend_worst": vis_to_event(trend["trend_vis_worst"]) == 1,
        "persistence": fog_now,
    }
    rows = []
    for name, fog in forecasts.items():
        rows.append({
            "forecast": name, "h": H, "n": int(use.sum()),
            "hits": int((fog & fog_later).sum()), "false_alarms": int((fog & ~fog_later).sum()),
            "formations": int((~fog_now & fog_later).sum()),
            "formations_forecast": int((~fog_now & fog_later & fog).sum()),
            "clearings": int((fog_now & ~fog_later).sum()),
            "clearings_forecast": int((fog_now & ~fog_later & ~fog).sum()),
            "clearing_calls": int((fog_now & ~fog).sum()),
        })
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "trend_transitions.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
