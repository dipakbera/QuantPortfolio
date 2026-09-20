import pandas as pd

from quantportfolio.signals import (
    SignalDirection,
    moving_average_trend_signal,
)


def test_moving_average_trend_signal_detects_direction():
    positive_prices = pd.Series(
        [100.0, 101.0, 102.0, 103.0, 110.0]
    )

    negative_prices = pd.Series(
        [110.0, 109.0, 108.0, 107.0, 100.0]
    )

    positive_result = moving_average_trend_signal(
        positive_prices,
        window=3,
    )

    negative_result = moving_average_trend_signal(
        negative_prices,
        window=3,
    )

    assert positive_result.direction is SignalDirection.POSITIVE
    assert negative_result.direction is SignalDirection.NEGATIVE


def test_moving_average_trend_signal_is_unavailable_with_insufficient_history():
    prices = pd.Series(
        [100.0, 101.0, 102.0]
    )

    result = moving_average_trend_signal(
        prices,
        window=5,
    )

    assert result.direction is SignalDirection.UNAVAILABLE
    assert result.value is None