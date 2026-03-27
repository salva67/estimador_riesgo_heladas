from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse
from pathlib import Path

import pandas as pd

from src.services.batch_service import score_points_dataframe


def main() -> None:
    parser = argparse.ArgumentParser(description="Scoring batch de lotes con NASA POWER")
    parser.add_argument("--input", type=str, required=True)
    parser.add_argument("--output", type=str, required=True)
    parser.add_argument("--start-year", type=int, default=1981)
    parser.add_argument("--end-year", type=int, default=2025)
    parser.add_argument("--event-threshold", type=float, default=3.0)
    parser.add_argument("--severe-threshold", type=float, default=0.0)
    parser.add_argument("--coverage-ratio", type=float, default=0.7)
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    result = score_points_dataframe(
        df,
        start_year=args.start_year,
        end_year=args.end_year,
        event_threshold=args.event_threshold,
        severe_threshold=args.severe_threshold,
        coverage_ratio=args.coverage_ratio,
    )

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out, index=False)
    print(f"Resultado guardado en: {out}")


if __name__ == "__main__":
    main()
