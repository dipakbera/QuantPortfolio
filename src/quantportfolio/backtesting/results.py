from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BacktestResult:
    """
    Results produced by a portfolio backtest.

    portfolio_returns and portfolio_value are indexed by
    holding-period timestamps.

    portfolio_weights, turnover and transaction_costs are indexed
    by rebalance timestamps.
    """

    portfolio_returns: pd.Series
    portfolio_value: pd.Series
    portfolio_weights: pd.DataFrame
    transaction_costs: pd.Series
    turnover: pd.Series