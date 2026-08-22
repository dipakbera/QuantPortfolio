from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BacktestResult:
    """
    Results produced by a portfolio backtest.

    portfolio_returns contains the portfolio return observations
    generated during the holding periods.

    portfolio_value contains the corresponding compounded
    portfolio value.

    transaction_costs contains transaction costs charged at
    rebalance timestamps, expressed as a fraction of portfolio
    value.

    turnover contains portfolio turnover at rebalance timestamps.
    """

    portfolio_returns: pd.Series
    portfolio_value: pd.Series
    transaction_costs: pd.Series
    turnover: pd.Series