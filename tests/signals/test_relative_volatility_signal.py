import pandas as pd

from quantportfolio.signals import (
    SignalDirection,
    relative_volatility_signal,
)


def test_relative_volatility_signal_detects_rising_and_falling_risk():
    falling_risk_prices = pd.Series(
        [
            100.0,
            110.0,
            95.0,
            112.0,
            90.0,
            100.0,
            101.0,
            100.5,
            101.5,
            101.0,
            102.0,
        ]
    )

    rising_risk_prices = pd.Series(
        [
            100.0,
            101.0,
            100.5,
            101.5,
            101.0,
            102.0,
            112.0,
            95.0,
            115.0,
            90.0,
            110.0,
        ]
    )

    falling_result = relative_volatility_signal(
        falling_risk_prices,
        recent_window=5,
        reference_window=5,
    )

    rising_result = relative_volatility_signal(
        rising_risk_prices,
        recent_window=5,
        reference_window=5,
    )

    assert (
        falling_result.direction
        is SignalDirection.POSITIVE
    )

    assert (
        rising_result.direction
        is SignalDirection.NEGATIVE
    )


def test_relative_volatility_signal_is_unavailable_with_insufficient_history():
    prices = pd.Series(
        [
            100.0,
            101.0,
            102.0,
            103.0,
            104.0,
        ]
    )

    result = relative_volatility_signal(
        prices,
        recent_window=3,
        reference_window=3,
    )

    assert (
        result.direction
        is SignalDirection.UNAVAILABLE
    )
    assert result.value is None