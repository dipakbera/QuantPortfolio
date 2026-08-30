from dataclasses import dataclass

import pandas as pd

from quantportfolio.backtesting.capital import (
    calculate_net_portfolio_returns,
)


@dataclass(frozen=True)
class BacktestResult:
    """
    Results produced by a portfolio backtest.

    portfolio_returns:
        Gross portfolio returns before transaction costs.

    portfolio_value:
        Portfolio value after transaction costs.

    portfolio_weights:
        Target portfolio weights at rebalance timestamps.

    transaction_costs:
        Transaction costs as fractions of portfolio capital.

    turnover:
        Portfolio turnover at rebalance timestamps.
    """

    portfolio_returns: pd.Series
    portfolio_value: pd.Series
    portfolio_weights: pd.DataFrame
    transaction_costs: pd.Series
    turnover: pd.Series

    @property
    def net_portfolio_returns(self) -> pd.Series:
        """
        Portfolio returns after transaction costs.

        Net returns are derived from gross portfolio returns
        and transaction costs rather than stored independently.
        """
        return calculate_net_portfolio_returns(
            self.portfolio_returns,
            self.transaction_costs,
        )