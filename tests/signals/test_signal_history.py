import pandas as pd

from quantportfolio.signals import (
    generate_composite_signal_history,
)


def _generate_history(
    prices: pd.Series,
    benchmark: pd.Series,
) -> pd.DataFrame:
    return generate_composite_signal_history(
        prices,
        benchmark,
        trend_window=3,
        momentum_periods=2,
        volatility_recent_window=2,
        volatility_reference_window=2,
        relative_strength_periods=2,
    )


def test_signal_history_eventually_produces_investment_indications():
    dates = pd.date_range(
        "2026-01-01",
        periods=10,
        freq="D",
    )

    prices = pd.Series(
        [
            100.0,
            101.0,
            102.0,
            103.0,
            104.0,
            105.0,
            107.0,
            109.0,
            111.0,
            113.0,
        ],
        index=dates,
    )

    benchmark = pd.Series(
        [
            100.0,
            100.5,
            101.0,
            101.5,
            102.0,
            102.5,
            103.0,
            103.5,
            104.0,
            104.5,
        ],
        index=dates,
    )

    result = _generate_history(
        prices,
        benchmark,
    )

    assert len(result) == 10

    assert (
        result["indication"]
        .ne("no_signal")
        .any()
    )


def test_signal_history_does_not_use_future_prices():
    dates = pd.date_range(
        "2026-01-01",
        periods=10,
        freq="D",
    )

    original_prices = pd.Series(
        [
            100.0,
            101.0,
            102.0,
            103.0,
            104.0,
            105.0,
            106.0,
            107.0,
            108.0,
            109.0,
        ],
        index=dates,
    )

    changed_future_prices = original_prices.copy()

    changed_future_prices.iloc[-2:] = [
        50.0,
        40.0,
    ]

    benchmark = pd.Series(
        [
            100.0,
            100.5,
            101.0,
            101.5,
            102.0,
            102.5,
            103.0,
            103.5,
            104.0,
            104.5,
        ],
        index=dates,
    )

    original_result = _generate_history(
        original_prices,
        benchmark,
    )

    changed_result = _generate_history(
        changed_future_prices,
        benchmark,
    )

    pd.testing.assert_frame_equal(
        original_result.iloc[:-2],
        changed_result.iloc[:-2],
    )