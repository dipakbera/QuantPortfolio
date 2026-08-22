import pandas as pd

from quantportfolio.backtesting.models import (
    BacktestConfig,
    RebalanceWindow,
)
from quantportfolio.backtesting.validation import (
    validate_backtest_config,
)


def _validate_timestamps(
    timestamps: pd.DatetimeIndex,
) -> None:
    if not isinstance(timestamps, pd.DatetimeIndex):
        raise ValueError(
            "Backtest timestamps must be a DatetimeIndex."
        )

    if timestamps.empty:
        raise ValueError(
            "Backtest timestamps cannot be empty."
        )

    if timestamps.hasnans:
        raise ValueError(
            "Backtest timestamps cannot contain missing values."
        )

    if not timestamps.is_unique:
        raise ValueError(
            "Backtest timestamps must be unique."
        )

    if not timestamps.is_monotonic_increasing:
        raise ValueError(
            "Backtest timestamps must be sorted in ascending order."
        )


def build_rebalance_schedule(
    timestamps: pd.DatetimeIndex,
    config: BacktestConfig,
) -> tuple[RebalanceWindow, ...]:
    """
    Build rolling estimation and holding windows.

    The estimation window ends before the rebalance timestamp.
    Therefore, holding-period observations are never used to
    determine the weights applied to them.
    """
    validate_backtest_config(config)
    _validate_timestamps(timestamps)

    if len(timestamps) <= config.lookback_observations:
        raise ValueError(
            "Backtest requires more timestamps than the lookback window."
        )

    rebalance_indices = list(
        range(
            config.lookback_observations,
            len(timestamps),
            config.rebalance_interval,
        )
    )

    windows: list[RebalanceWindow] = []

    for position, rebalance_index in enumerate(rebalance_indices):
        next_rebalance_index = (
            rebalance_indices[position + 1]
            if position + 1 < len(rebalance_indices)
            else len(timestamps)
        )

        windows.append(
            RebalanceWindow(
                estimation_start=timestamps[
                    rebalance_index - config.lookback_observations
                ],
                estimation_end=timestamps[rebalance_index - 1],
                rebalance_timestamp=timestamps[rebalance_index],
                holding_start=timestamps[rebalance_index],
                holding_end=timestamps[
                    next_rebalance_index - 1
                ],
            )
        )

    return tuple(windows)