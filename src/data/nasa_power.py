from __future__ import annotations

import math
from pathlib import Path
from typing import Optional

import pandas as pd
import requests

from src.config import (
    DEFAULT_COMMUNITY,
    DEFAULT_TIME_STANDARD,
    POWER_BASE_URL,
    POWER_CACHE_DIR,
)


class NASA_POWER_Error(RuntimeError):
    pass


def _cache_filename(lat: float, lon: float, start_year: int, end_year: int) -> Path:
    lat_s = f"{lat:.4f}".replace("-", "m").replace(".", "p")
    lon_s = f"{lon:.4f}".replace("-", "m").replace(".", "p")
    return POWER_CACHE_DIR / f"power_t2mmin_{lat_s}_{lon_s}_{start_year}_{end_year}.csv"


def fetch_power_daily_tmin(
    lat: float,
    lon: float,
    start_year: int,
    end_year: int,
    timeout: int = 60,
) -> pd.DataFrame:
    params = {
        "parameters": "T2M_MIN",
        "community": DEFAULT_COMMUNITY,
        "longitude": lon,
        "latitude": lat,
        "start": f"{start_year}0101",
        "end": f"{end_year}1231",
        "format": "JSON",
        "time-standard": DEFAULT_TIME_STANDARD,
    }

    response = requests.get(POWER_BASE_URL, params=params, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    if "properties" not in payload or "parameter" not in payload["properties"]:
        raise NASA_POWER_Error("Respuesta inesperada de NASA POWER.")

    values = payload["properties"]["parameter"].get("T2M_MIN", {})
    if not values:
        raise NASA_POWER_Error("NASA POWER no devolvió valores para T2M_MIN.")

    df = pd.DataFrame(
        {
            "date": pd.to_datetime(list(values.keys()), format="%Y%m%d", errors="coerce"),
            "tmin": list(values.values()),
        }
    ).dropna(subset=["date"])

    df["tmin"] = pd.to_numeric(df["tmin"], errors="coerce")
    df.loc[df["tmin"] < -900, "tmin"] = math.nan
    df = df.sort_values("date").reset_index(drop=True)
    return df


def load_or_fetch_power_daily_tmin(
    lat: float,
    lon: float,
    start_year: int,
    end_year: int,
    force_refresh: bool = False,
) -> pd.DataFrame:
    cache_file = _cache_filename(lat, lon, start_year, end_year)
    if cache_file.exists() and not force_refresh:
        df = pd.read_csv(cache_file, parse_dates=["date"])
        return df.sort_values("date").reset_index(drop=True)

    df = fetch_power_daily_tmin(lat=lat, lon=lon, start_year=start_year, end_year=end_year)
    df.to_csv(cache_file, index=False)
    return df
