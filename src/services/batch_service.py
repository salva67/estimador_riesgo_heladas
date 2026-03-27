from __future__ import annotations

import pandas as pd

from src.services.inference_service import evaluate_lot


REQUIRED_COLUMNS = {"lat", "lon", "cultivo"}


def score_points_dataframe(
    df: pd.DataFrame,
    start_year: int,
    end_year: int,
    event_threshold: float = 3.0,
    severe_threshold: float = 0.0,
    coverage_ratio: float = 0.70,
) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas obligatorias: {sorted(missing)}")

    rows = []
    for _, row in df.iterrows():
        evaluation = evaluate_lot(
            lat=float(row["lat"]),
            lon=float(row["lon"]),
            cultivo=str(row["cultivo"]),
            start_year=start_year,
            end_year=end_year,
            event_threshold=event_threshold,
            severe_threshold=severe_threshold,
            coverage_ratio=coverage_ratio,
        )
        out = {
            "id_lote": row.get("id_lote", None),
            "lat": row["lat"],
            "lon": row["lon"],
            "cultivo": row["cultivo"],
            "macrozona": evaluation["context"]["macrozone"],
            "window_start": evaluation["context"]["window"]["start_md"],
            "window_end": evaluation["context"]["window"]["end_md"],
            "prob_event_main": evaluation["metrics"]["prob_event_main"],
            "prob_event_severe": evaluation["metrics"]["prob_event_severe"],
            "score": evaluation["metrics"]["score"],
            "category": evaluation["metrics"]["category"],
            "n_years_evaluated": evaluation["metrics"]["n_years_evaluated"],
            "min_tmin_hist": evaluation["metrics"]["min_tmin_hist"],
            "p10_tmin_window": evaluation["metrics"]["p10_tmin_window"],
        }
        rows.append(out)

    return pd.DataFrame(rows)
