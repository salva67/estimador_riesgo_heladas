from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse
from pathlib import Path

from src.data.nasa_power import load_or_fetch_power_daily_tmin


def main() -> None:
    parser = argparse.ArgumentParser(description="Descarga histórico diario de T2M_MIN desde NASA POWER")
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lon", type=float, required=True)
    parser.add_argument("--start-year", type=int, default=1981)
    parser.add_argument("--end-year", type=int, default=2025)
    parser.add_argument("--output", type=str, default="")
    parser.add_argument("--force-refresh", action="store_true")
    args = parser.parse_args()

    df = load_or_fetch_power_daily_tmin(
        lat=args.lat,
        lon=args.lon,
        start_year=args.start_year,
        end_year=args.end_year,
        force_refresh=args.force_refresh,
    )

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        print(f"Guardado en: {out}")
    else:
        print(df.head())
        print(df.tail())
        print(f"Filas: {len(df)}")


if __name__ == "__main__":
    main()
