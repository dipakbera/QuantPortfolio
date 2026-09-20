import pandas as pd

from quantportfolio.signals.composite import composite_signal
from quantportfolio.signals.momentum import rate_of_change_signal
from quantportfolio.signals.relative_strength import relative_strength_signal
from quantportfolio.signals.trend import moving_average_trend_signal
from quantportfolio.signals.volatility import relative_volatility_signal


def generate_composite_signal_history(
    prices: pd.Series,
    benchmark_prices: pd.Series,
    *,
    trend_window: int,
    momentum_periods: int,
    volatility_recent_window: int,
    volatility_reference_window: int,
    relative_strength_periods: int,
) -> pd.DataFrame:
    if not isinstance(prices, pd.Series):
        raise TypeError("prices must be a pandas Series.")

    if not isinstance(benchmark_prices, pd.Series):
        raise TypeError(
            "benchmark_prices must be a pandas Series."
        )

    aligned = pd.concat(
        [
            pd.to_numeric(
                prices,
                errors="coerce",
            ).rename("asset"),
            pd.to_numeric(
                benchmark_prices,
                errors="coerce",
            ).rename("benchmark"),
        ],
        axis=1,
        join="inner",
    ).dropna()

    if aligned.empty:
        return pd.DataFrame(
            columns=[
                "trend",
                "momentum",
                "volatility",
                "relative_strength",
                "indication",
                "score",
                "available_signals",
            ]
        )

    records: list[dict[str, object]] = []

    for position in range(len(aligned)):
        historical_data = aligned.iloc[: position + 1]

        asset_history = historical_data["asset"]
        benchmark_history = historical_data["benchmark"]

        trend = moving_average_trend_signal(
            asset_history,
            window=trend_window,
        )

        momentum = rate_of_change_signal(
            asset_history,
            periods=momentum_periods,
        )

        volatility = relative_volatility_signal(
            asset_history,
            recent_window=volatility_recent_window,
            reference_window=volatility_reference_window,
        )

        relative_strength = relative_strength_signal(
            asset_history,
            benchmark_history,
            periods=relative_strength_periods,
        )

        composite = composite_signal(
            trend=trend,
            momentum=momentum,
            volatility=volatility,
            relative_strength=relative_strength,
        )

        records.append(
            {
                "timestamp": aligned.index[position],
                "trend": trend.direction.value,
                "momentum": momentum.direction.value,
                "volatility": volatility.direction.value,
                "relative_strength": (
                    relative_strength.direction.value
                ),
                "indication": composite.indication.value,
                "score": composite.score,
                "available_signals": (
                    composite.available_signals
                ),
            }
        )

    result = pd.DataFrame.from_records(records)

    return result.set_index("timestamp")