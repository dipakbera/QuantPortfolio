import pandas as pd

from quantportfolio.signals import (
    SignalDirection,
    rate_of_change_signal,
)


def test_rate_of_change_signal_detects_direction():
    rising_prices = pd.Series(
        [100.0, 102.0, 104.0, 106.0, 110.0]
    )

    falling_prices = pd.Series(
        [110.0, 108.0, 106.0, 104.0, 100.0]
    )

    positive_result = rate_of_change_signal(
        rising_prices,
        periods=3,
    )

    negative_result = rate_of_change_signal(
        falling_prices,
        periods=3,
    )

    assert positive_result.direction is SignalDirection.POSITIVE
    assert negative_result.direction is SignalDirection.NEGATIVE


def test_rate_of_change_signal_is_unavailable_with_insufficient_history():
    prices = pd.Series(
        [100.0, 102.0, 104.0]
    )

    result = rate_of_change_signal(
        prices,
        periods=3,
    )

    assert result.direction is SignalDirection.UNAVAILABLE
    assert result.value is None