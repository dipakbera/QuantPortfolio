import pandas as pd

from quantportfolio.signals import (
    SignalDirection,
    relative_strength_signal,
)


def test_relative_strength_signal_detects_outperformance_and_underperformance():
    dates = pd.date_range(
        "2026-01-01",
        periods=5,
        freq="D",
    )

    benchmark = pd.Series(
        [100.0, 101.0, 102.0, 103.0, 104.0],
        index=dates,
    )

    outperforming_asset = pd.Series(
        [100.0, 102.0, 104.0, 107.0, 110.0],
        index=dates,
    )

    underperforming_asset = pd.Series(
        [100.0, 100.5, 101.0, 101.5, 102.0],
        index=dates,
    )

    positive_result = relative_strength_signal(
        outperforming_asset,
        benchmark,
        periods=4,
    )

    negative_result = relative_strength_signal(
        underperforming_asset,
        benchmark,
        periods=4,
    )

    assert (
        positive_result.direction
        is SignalDirection.POSITIVE
    )

    assert (
        negative_result.direction
        is SignalDirection.NEGATIVE
    )


def test_relative_strength_signal_is_unavailable_with_insufficient_overlap():
    asset = pd.Series(
        [100.0, 102.0, 104.0],
        index=pd.date_range(
            "2026-01-01",
            periods=3,
            freq="D",
        ),
    )

    benchmark = pd.Series(
        [100.0, 101.0, 102.0],
        index=pd.date_range(
            "2026-01-02",
            periods=3,
            freq="D",
        ),
    )

    result = relative_strength_signal(
        asset,
        benchmark,
        periods=3,
    )

    assert (
        result.direction
        is SignalDirection.UNAVAILABLE
    )

    assert result.value is None