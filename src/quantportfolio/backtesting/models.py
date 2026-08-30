from dataclasses import dataclass

import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights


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
class HoldingPeriodResult:
    """
    Result of holding a portfolio without trading during one
    backtest holding window.

    portfolio_returns:
        Periodic portfolio returns generated using the portfolio
        weights that actually exist at the start of each period.

    ending_weights:
        Portfolio weights after asset returns have caused the
        initial target weights to drift.
    """

    portfolio_returns: pd.Series
    ending_weights: PortfolioWeights