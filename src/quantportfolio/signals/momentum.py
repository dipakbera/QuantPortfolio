import math

import pandas as pd

from quantportfolio.signals.models import (
    SignalDirection,
    SignalResult,
)


def rate_of_change_signal(
    prices: pd.Series,
    *,
    periods: int,
) -> SignalResult:
    if not isinstance(prices, pd.Series):
        raise TypeError("prices must be a pandas Series.")

    if not isinstance(periods, int) or isinstance(periods, bool):
        raise TypeError("periods must be an integer.")

    if periods <= 0:
        raise ValueError("periods must be greater than zero.")

    clean_prices = pd.to_numeric(
        prices,
        errors="coerce",
    ).dropna()

    required_observations = periods + 1

    if len(clean_prices) < required_observations:
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason=(
                f"At least {required_observations} valid price "
                "observations are required."
            ),
        )

    latest_price = float(clean_prices.iloc[-1])
    reference_price = float(clean_prices.iloc[-(periods + 1)])

    if not math.isfinite(latest_price):
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason="Latest price is not finite.",
        )

    if not math.isfinite(reference_price) or reference_price <= 0:
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason="Reference price must be finite and greater than zero.",
        )

    rate_of_change = (latest_price / reference_price) - 1.0

    if rate_of_change > 0:
        direction = SignalDirection.POSITIVE
        reason = (
            f"Price increased over the previous {periods} "
            "observations."
        )
    elif rate_of_change < 0:
        direction = SignalDirection.NEGATIVE
        reason = (
            f"Price decreased over the previous {periods} "
            "observations."
        )
    else:
        direction = SignalDirection.NEUTRAL
        reason = (
            f"Price was unchanged over the previous {periods} "
            "observations."
        )

    return SignalResult(
        direction=direction,
        value=rate_of_change,
        reason=reason,
    )