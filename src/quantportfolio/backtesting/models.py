from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BacktestConfig:
    """
    Configuration for a rolling portfolio backtest.
    """
    initial_capital: float
    lookback_observations: int
    rebalance_interval: int
    transaction_cost_rate: float = 0.0


@dataclass(frozen=True)
class RebalanceWindow:
    """
    One estimation and holding period in a backtest schedule.

    All end timestamps are inclusive.
    """
    estimation_start: pd.Timestamp
    estimation_end: pd.Timestamp
    rebalance_timestamp: pd.Timestamp
    holding_start: pd.Timestamp
    holding_end: pd.Timestamp
