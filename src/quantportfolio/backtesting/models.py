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

@dataclass(frozen=True)
class BacktestResult:
    """
    Results produced by a rolling portfolio backtest.

    portfolio_returns and portfolio_value are indexed by
    holding-period timestamps.

    turnover and transaction_costs are indexed by
    rebalance timestamps.
    """
    portfolio_returns: pd.Series
    portfolio_value: pd.Series
    turnover: pd.Series
    transaction_costs: pd.Series