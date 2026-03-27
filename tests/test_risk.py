import pandas as pd

from src.domain.risk import apply_window, compute_frost_metrics


def test_apply_window_non_wrap():
    df = pd.DataFrame(
        {
            "date": pd.date_range("2020-09-25", "2020-10-05", freq="D"),
            "tmin": range(11),
        }
    )
    out = apply_window(df, "10-01", "10-03")
    assert len(out) == 3
    assert out["season_year"].nunique() == 1


def test_compute_frost_metrics_basic():
    dates = pd.to_datetime([
        "2020-10-01", "2020-10-02", "2020-10-03",
        "2021-10-01", "2021-10-02", "2021-10-03",
    ])
    tmin = [4.0, 2.5, 5.0, 1.0, -1.0, 4.5]
    df = pd.DataFrame({"date": dates, "tmin": tmin})
    metrics, yearly, monthly = compute_frost_metrics(
        df,
        start_md="10-01",
        end_md="10-03",
        event_threshold=3.0,
        severe_threshold=0.0,
        coverage_ratio=1.0,
    )
    assert metrics["n_years_evaluated"] == 2
    assert round(metrics["prob_event_main"], 2) == 1.00
    assert round(metrics["prob_event_severe"], 2) == 0.50
    assert len(yearly) == 2
    assert not monthly.empty
