import math
from numbers import Real

from quantportfolio.backtesting.models import BacktestConfig


def validate_backtest_config(
    config: BacktestConfig,
) -> None:
    """
    Validate rolling backtest configuration.
    """
    if (
        not isinstance(config.initial_capital, Real)
        or isinstance(config.initial_capital, bool)
        or not math.isfinite(config.initial_capital)
        or config.initial_capital <= 0
    ):
        raise ValueError(
            "Initial capital must be a positive finite numeric value."
        )

    if (
        not isinstance(config.lookback_observations, int)
        or isinstance(config.lookback_observations, bool)
        or config.lookback_observations <= 0
    ):
        raise ValueError(
            "Lookback observations must be a positive integer."
        )

    if (
        not isinstance(config.rebalance_interval, int)
        or isinstance(config.rebalance_interval, bool)
        or config.rebalance_interval <= 0
    ):
        raise ValueError(
            "Rebalance interval must be a positive integer."
        )

    if (
        not isinstance(config.transaction_cost_rate, Real)
        or isinstance(config.transaction_cost_rate, bool)
        or not math.isfinite(config.transaction_cost_rate)
        or config.transaction_cost_rate < 0
    ):
        raise ValueError(
            "Transaction cost rate must be a non-negative finite numeric value."
        )