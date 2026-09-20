import math

import pandas as pd

from quantportfolio.signals.models import (
    SignalDirection,
    SignalResult,
)


def moving_average_trend_signal(
    prices: pd.Series,
    *,
    window: int,
) -> SignalResult:
    if not isinstance(prices, pd.Series):
        raise TypeError("prices must be a pandas Series.")

    if not isinstance(window, int) or isinstance(window, bool):
        raise TypeError("window must be an integer.")

    if window <= 0:
        raise ValueError("window must be greater than zero.")

    clean_prices = pd.to_numeric(
        prices,
        errors="coerce",
    ).dropna()

    if len(clean_prices) < window:
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason=(
                f"At least {window} valid price observations "
                "are required."
            ),
        )

    latest_price = float(clean_prices.iloc[-1])

    moving_average = float(
        clean_prices.iloc[-window:].mean()
    )

    if not math.isfinite(latest_price):
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason="Latest price is not finite.",
        )

    if not math.isfinite(moving_average):
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason="Moving average is not finite.",
        )

    if latest_price > moving_average:
        direction = SignalDirection.POSITIVE
        reason = (
            "Latest price is above the "
            f"{window}-observation moving average."
        )
    elif latest_price < moving_average:
        direction = SignalDirection.NEGATIVE
        reason = (
            "Latest price is below the "
            f"{window}-observation moving average."
        )
    else:
        direction = SignalDirection.NEUTRAL
        reason = (
            "Latest price is equal to the "
            f"{window}-observation moving average."
        )

    return SignalResult(
        direction=direction,
        value=moving_average,
        reason=reason,
    )