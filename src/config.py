from __future__ import annotations

from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
POWER_CACHE_DIR = RAW_DIR / "power_cache"

POWER_BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
DEFAULT_START_YEAR = 1981
DEFAULT_END_YEAR = datetime.utcnow().year
DEFAULT_TIME_STANDARD = "LST"
DEFAULT_COMMUNITY = "AG"

for path in [DATA_DIR, RAW_DIR, PROCESSED_DIR, POWER_CACHE_DIR]:
    path.mkdir(parents=True, exist_ok=True)
