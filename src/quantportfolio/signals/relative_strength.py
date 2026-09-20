import math

import pandas as pd

from quantportfolio.signals.models import (
    SignalDirection,
    SignalResult,
)


def relative_strength_signal(
    prices: pd.Series,
    benchmark_prices: pd.Series,
    *,
    periods: int,
) -> SignalResult:
    if not isinstance(prices, pd.Series):
        raise TypeError("prices must be a pandas Series.")

    if not isinstance(benchmark_prices, pd.Series):
        raise TypeError(
            "benchmark_prices must be a pandas Series."
        )

    if not isinstance(periods, int) or isinstance(periods, bool):
        raise TypeError("periods must be an integer.")

    if periods <= 0:
        raise ValueError("periods must be greater than zero.")

    aligned = pd.concat(
        [
            pd.to_numeric(prices, errors="coerce").rename("asset"),
            pd.to_numeric(
                benchmark_prices,
                errors="coerce",
            ).rename("benchmark"),
        ],
        axis=1,
        join="inner",
    ).dropna()

    required_observations = periods + 1

    if len(aligned) < required_observations:
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason=(
                f"At least {required_observations} aligned price "
                "observations are required."
            ),
        )

    asset_start = float(
        aligned["asset"].iloc[-(periods + 1)]
    )
    asset_end = float(
        aligned["asset"].iloc[-1]
    )

    benchmark_start = float(
        aligned["benchmark"].iloc[-(periods + 1)]
    )
    benchmark_end = float(
        aligned["benchmark"].iloc[-1]
    )

    values = (
        asset_start,
        asset_end,
        benchmark_start,
        benchmark_end,
    )

    if not all(math.isfinite(value) for value in values):
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason="Aligned prices must be finite.",
        )

    if asset_start <= 0 or benchmark_start <= 0:
        return SignalResult(
            direction=SignalDirection.UNAVAILABLE,
            value=None,
            reason=(
                "Starting prices must be greater than zero."
            ),
        )

    asset_return = (
        asset_end / asset_start
    ) - 1.0

    benchmark_return = (
        benchmark_end / benchmark_start
    ) - 1.0

    relative_return = (
        asset_return - benchmark_return
    )

    if relative_return > 0:
        direction = SignalDirection.POSITIVE
        reason = (
            f"Asset outperformed the benchmark over "
            f"the previous {periods} observations."
        )

    elif relative_return < 0:
        direction = SignalDirection.NEGATIVE
        reason = (
            f"Asset underperformed the benchmark over "
            f"the previous {periods} observations."
        )

    else:
        direction = SignalDirection.NEUTRAL
        reason = (
            f"Asset matched the benchmark return over "
            f"the previous {periods} observations."
        )

    return SignalResult(
        direction=direction,
        value=relative_return,
        reason=reason,
    )