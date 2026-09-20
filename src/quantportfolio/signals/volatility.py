import math

import pandas as pd

from quantportfolio.signals.models import (
    SignalDirection,
    SignalResult,
)


def relative_volatility_signal(
    prices: pd.Series,
    *,
    recent_window: int,
    reference_window: int,
) -> SignalResult:
    if not isinstance(prices, pd.Series):
        raise TypeError("prices must be a pandas Series.")

    if not isinstance(recent_window, int) or isinstance(
        recent_window,
        bool,
    ):
        raise TypeError("recent_window must be an integer.")

    if not isinstance(reference_window, int) or isinstance(
        reference_window,
        bool,
    ):
        raise TypeError("reference_window must be an integer.")

    if recent_window < 2:
        raise ValueError(
            "recent_window must be at least 2."
        )

    if reference_window < 2:
        raise ValueError(
            "reference_window must be at least 2."
        )

    clean_prices = pd.to_numeric(
        prices,
        errors="coerce",
    ).dropna()

    required_prices = (
        recent_window
        + reference_window
        + 1
    )

    if len(clean_prices) < required_prices:
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason=(
                f"At least {required_prices} valid price "
                "observations are required."
            ),
        )

    returns = clean_prices.pct_change().dropna()

    recent_returns = returns.iloc[-recent_window:]

    reference_returns = returns.iloc[
        -(recent_window + reference_window):-recent_window
    ]

    recent_volatility = float(
        recent_returns.std()
    )

    reference_volatility = float(
        reference_returns.std()
    )

    if (
        not math.isfinite(recent_volatility)
        or not math.isfinite(reference_volatility)
        or reference_volatility <= 0
    ):
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason=(
                "Relative volatility cannot be calculated "
                "from the available price history."
            ),
        )

    volatility_ratio = (
        recent_volatility / reference_volatility
    )

    if volatility_ratio < 1.0:
        direction = SignalDirection.POSITIVE
        reason = (
            "Recent volatility is lower than "
            "reference-period volatility."
        )

    elif volatility_ratio > 1.0:
        direction = SignalDirection.NEGATIVE
        reason = (
            "Recent volatility is higher than "
            "reference-period volatility."
        )

    else:
        direction = SignalDirection.NEUTRAL
        reason = (
            "Recent volatility is equal to "
            "reference-period volatility."
        )

    return SignalResult(
        direction=direction,
        value=volatility_ratio,
        reason=reason,
    )