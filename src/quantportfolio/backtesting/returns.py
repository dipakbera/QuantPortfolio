import pandas as pd

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.portfolio.validation import (
    validate_portfolio_weights,
)
from quantportfolio.returns.models import ReturnData


def calculate_holding_period_returns(
    return_data: ReturnData,
    portfolio_weights: PortfolioWeights,
    window: RebalanceWindow,
) -> pd.Series:
    """
    Calculate daily portfolio returns during one holding window.

    Portfolio weights are fixed for the entire holding period.
    """
    validate_portfolio_weights(portfolio_weights)

    required_columns = {"timestamp", "symbol", "return"}

    if not required_columns.issubset(return_data.frame.columns):
        raise ValueError(
            "Return data must contain timestamp, symbol, and return columns."
        )

    if not pd.api.types.is_numeric_dtype(
        return_data.frame["return"]
    ):
        raise ValueError(
            "Return data values must be numeric."
        )

    holding_returns = return_data.frame.loc[
        (
            return_data.frame["timestamp"]
            >= window.holding_start
        )
        & (
            return_data.frame["timestamp"]
            <= window.holding_end
        ),
        ["timestamp", "symbol", "return"],
    ].copy()

    if holding_returns.empty:
        raise ValueError(
            "Return data does not contain the holding period."
        )

    if holding_returns.duplicated(
        subset=["timestamp", "symbol"]
    ).any():
        raise ValueError(
            "Return data cannot contain duplicate timestamp-symbol pairs."
        )

    returns_by_symbol = holding_returns.pivot(
        index="timestamp",
        columns="symbol",
        values="return",
    ).sort_index()

    portfolio_asset_returns = returns_by_symbol.reindex(
        columns=portfolio_weights.weights.index,
    )

    if portfolio_asset_returns.isna().any().any():
        raise ValueError(
            "Holding period contains missing portfolio asset returns."
        )

    portfolio_returns = portfolio_asset_returns @ (
        portfolio_weights.weights
    )
    portfolio_returns.name = "portfolio_return"

    return portfolio_returns