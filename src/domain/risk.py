from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import numpy as np
import pandas as pd


MONTH_NAMES_ES = {
    1: "Ene",
    2: "Feb",
    3: "Mar",
    4: "Abr",
    5: "May",
    6: "Jun",
    7: "Jul",
    8: "Ago",
    9: "Sep",
    10: "Oct",
    11: "Nov",
    12: "Dic",
}


@dataclass
class WindowInfo:
    start_md: str
    end_md: str
    description: str


def _window_expected_days(start_md: str, end_md: str) -> int:
    year = 2001
    start_dt = datetime.strptime(f"{year}-{start_md}", "%Y-%m-%d")
    end_dt = datetime.strptime(f"{year}-{end_md}", "%Y-%m-%d")
    if end_dt >= start_dt:
        return (end_dt - start_dt).days + 1
    next_end = datetime.strptime(f"{year+1}-{end_md}", "%Y-%m-%d")
    return (next_end - start_dt).days + 1


def apply_window(df: pd.DataFrame, start_md: str, end_md: str) -> pd.DataFrame:
    data = df.copy()
    data["date"] = pd.to_datetime(data["date"])
    data["md"] = data["date"].dt.strftime("%m-%d")

    wrap = start_md > end_md
    if wrap:
        in_window = (data["md"] >= start_md) | (data["md"] <= end_md)
        season_year = np.where(data["md"] >= start_md, data["date"].dt.year + 1, data["date"].dt.year)
    else:
        in_window = (data["md"] >= start_md) & (data["md"] <= end_md)
        season_year = data["date"].dt.year

    window_df = data.loc[in_window].copy()
    window_df["season_year"] = season_year[in_window]
    return window_df.reset_index(drop=True)


def classify_score(score: float) -> str:
    if score < 25:
        return "bajo"
    if score < 50:
        return "medio"
    if score < 75:
        return "alto"
    return "muy_alto"


def compute_score(prob_event_main: float, prob_event_severe: float, min_tmin_hist: float | None) -> float:
    severity_component = 0.0
    if pd.notna(min_tmin_hist):
        if min_tmin_hist <= -6:
            severity_component = 0.20
        elif min_tmin_hist <= -4:
            severity_component = 0.14
        elif min_tmin_hist <= -2:
            severity_component = 0.08
        elif min_tmin_hist <= 0:
            severity_component = 0.04

    raw = (0.65 * prob_event_main) + (0.35 * prob_event_severe) + severity_component
    return float(np.clip(raw * 100, 0, 100))


def summarize_monthly(window_df: pd.DataFrame, event_threshold: float, severe_threshold: float) -> pd.DataFrame:
    if window_df.empty:
        return pd.DataFrame(columns=["month", "month_name", "pct_days_le_main", "pct_days_le_severe", "avg_tmin"])

    monthly = (
        window_df.assign(
            month=window_df["date"].dt.month,
            le_main=window_df["tmin"] <= event_threshold,
            le_severe=window_df["tmin"] <= severe_threshold,
        )
        .groupby("month", as_index=False)
        .agg(
            pct_days_le_main=("le_main", "mean"),
            pct_days_le_severe=("le_severe", "mean"),
            avg_tmin=("tmin", "mean"),
        )
    )
    monthly["month_name"] = monthly["month"].map(MONTH_NAMES_ES)
    return monthly[["month", "month_name", "pct_days_le_main", "pct_days_le_severe", "avg_tmin"]]


def compute_frost_metrics(
    df: pd.DataFrame,
    start_md: str,
    end_md: str,
    event_threshold: float = 3.0,
    severe_threshold: float = 0.0,
    coverage_ratio: float = 0.70,
) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    window_df = apply_window(df, start_md=start_md, end_md=end_md)
    expected_days = _window_expected_days(start_md, end_md)
    min_obs_required = max(1, int(np.ceil(expected_days * coverage_ratio)))

    if window_df.empty:
        yearly = pd.DataFrame(
            columns=[
                "season_year",
                "n_obs",
                "event_main",
                "event_severe",
                "days_le_main",
                "days_le_severe",
                "min_tmin",
                "avg_tmin",
            ]
        )
        metrics = {
            "prob_event_main": np.nan,
            "prob_event_severe": np.nan,
            "avg_days_le_main": np.nan,
            "avg_days_le_severe": np.nan,
            "min_tmin_hist": np.nan,
            "p10_tmin_window": np.nan,
            "score": np.nan,
            "category": "sin_datos",
            "n_years_evaluated": 0,
        }
        return metrics, yearly, summarize_monthly(window_df, event_threshold, severe_threshold)

    per_year = (
        window_df.groupby("season_year", as_index=False)
        .agg(
            n_obs=("tmin", lambda s: s.notna().sum()),
            event_main=("tmin", lambda s: (s <= event_threshold).any()),
            event_severe=("tmin", lambda s: (s <= severe_threshold).any()),
            days_le_main=("tmin", lambda s: (s <= event_threshold).sum()),
            days_le_severe=("tmin", lambda s: (s <= severe_threshold).sum()),
            min_tmin=("tmin", "min"),
            avg_tmin=("tmin", "mean"),
        )
    )
    per_year = per_year.loc[per_year["n_obs"] >= min_obs_required].copy().reset_index(drop=True)

    if per_year.empty:
        metrics = {
            "prob_event_main": np.nan,
            "prob_event_severe": np.nan,
            "avg_days_le_main": np.nan,
            "avg_days_le_severe": np.nan,
            "min_tmin_hist": np.nan,
            "p10_tmin_window": np.nan,
            "score": np.nan,
            "category": "sin_datos",
            "n_years_evaluated": 0,
        }
        return metrics, per_year, summarize_monthly(window_df, event_threshold, severe_threshold)

    valid_years = per_year["season_year"].tolist()
    valid_window_df = window_df.loc[window_df["season_year"].isin(valid_years)].copy()

    prob_event_main = float(per_year["event_main"].mean())
    prob_event_severe = float(per_year["event_severe"].mean())
    avg_days_le_main = float(per_year["days_le_main"].mean())
    avg_days_le_severe = float(per_year["days_le_severe"].mean())
    min_tmin_hist = float(per_year["min_tmin"].min())
    p10_tmin_window = float(valid_window_df["tmin"].quantile(0.10))
    score = compute_score(prob_event_main, prob_event_severe, min_tmin_hist)
    category = classify_score(score)

    metrics = {
        "prob_event_main": prob_event_main,
        "prob_event_severe": prob_event_severe,
        "avg_days_le_main": avg_days_le_main,
        "avg_days_le_severe": avg_days_le_severe,
        "min_tmin_hist": min_tmin_hist,
        "p10_tmin_window": p10_tmin_window,
        "score": score,
        "category": category,
        "n_years_evaluated": int(len(per_year)),
    }
    monthly = summarize_monthly(valid_window_df, event_threshold, severe_threshold)
    return metrics, per_year, monthly


def build_explanation(metrics: dict, macrozone: str, window: dict, event_threshold: float, severe_threshold: float) -> list[str]:
    if metrics.get("n_years_evaluated", 0) == 0:
        return [
            "No hubo suficientes datos válidos en la ventana seleccionada.",
            "Probá ampliar el rango temporal o revisar la cobertura del punto.",
        ]

    exp = [
        f"Macrozona asignada: {macrozone}.",
        f"Ventana analizada: {window['start_md']} a {window['end_md']} ({window['description']}).",
        f"Probabilidad histórica de al menos un evento <= {event_threshold:.1f}°C: {metrics['prob_event_main']:.1%}.",
        f"Probabilidad histórica de al menos un evento <= {severe_threshold:.1f}°C: {metrics['prob_event_severe']:.1%}.",
    ]
    if pd.notna(metrics.get("min_tmin_hist")):
        exp.append(f"Mínima histórica observada en la ventana: {metrics['min_tmin_hist']:.1f}°C.")
    exp.append(f"La categoría final resultó: {metrics['category'].replace('_', ' ')}.")
    return exp
