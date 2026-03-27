from __future__ import annotations

from src.data.nasa_power import load_or_fetch_power_daily_tmin
from src.domain.risk import build_explanation, compute_frost_metrics
from src.domain.windows import get_crop_window
from src.domain.zones import assign_macrozone
from src.validators import validate_crop, validate_lat_lon


def evaluate_lot(
    lat: float,
    lon: float,
    cultivo: str,
    start_year: int,
    end_year: int,
    event_threshold: float = 3.0,
    severe_threshold: float = 0.0,
    coverage_ratio: float = 0.70,
    force_refresh: bool = False,
    window_override: dict | None = None,
) -> dict:
    validate_lat_lon(lat, lon)
    cultivo = validate_crop(cultivo)
    macrozone = assign_macrozone(lat, lon)
    window = get_crop_window(cultivo, macrozone, override=window_override)

    climate = load_or_fetch_power_daily_tmin(
        lat=lat,
        lon=lon,
        start_year=start_year,
        end_year=end_year,
        force_refresh=force_refresh,
    )

    metrics, yearly_detail, monthly_summary = compute_frost_metrics(
        climate,
        start_md=window["start_md"],
        end_md=window["end_md"],
        event_threshold=event_threshold,
        severe_threshold=severe_threshold,
        coverage_ratio=coverage_ratio,
    )

    explanation = build_explanation(
        metrics=metrics,
        macrozone=macrozone,
        window=window,
        event_threshold=event_threshold,
        severe_threshold=severe_threshold,
    )

    return {
        "input": {
            "lat": lat,
            "lon": lon,
            "cultivo": cultivo,
            "start_year": start_year,
            "end_year": end_year,
        },
        "context": {
            "macrozone": macrozone,
            "window": window,
            "source": "NASA POWER - T2M_MIN daily",
        },
        "metrics": metrics,
        "yearly_detail": yearly_detail,
        "monthly_summary": monthly_summary,
        "explanation": explanation,
    }
