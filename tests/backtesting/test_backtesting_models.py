import pandas as pd
import pytest

# from quantportfolio.backtesting.models import BacktestResult
from quantportfolio.backtesting.results import (
    BacktestResult,
)

def test_backtest_result_stores_backtest_outputs():
    index = pd.date_range(
        "2024-01-01",
        periods=2,
        freq="B",
        tz="UTC",
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [0.01, 0.02],
        index=index,
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [1010.0, 1030.2],
        index=index,
        name="portfolio_value",
    )

    portfolio_weights = pd.DataFrame(
        {
            "AAPL": [0.5],
            "MSFT": [0.5],
        },
        index=pd.DatetimeIndex(
            [index[0]],
            name="timestamp",
        ),
    )

    turnover = pd.Series(
        [1.0],
        index=pd.DatetimeIndex(
            [index[0]],
            name="timestamp",
        ),
        name="turnover",
    )

    transaction_costs = pd.Series(
        [0.001],
        index=turnover.index,
        name="transaction_cost",
    )

    result = BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        turnover=turnover,
        transaction_costs=transaction_costs,
        portfolio_weights=portfolio_weights,
    )

    pd.testing.assert_series_equal(
        result.portfolio_returns,
        portfolio_returns,
    )

    pd.testing.assert_series_equal(
        result.portfolio_value,
        portfolio_value,
    )

    pd.testing.assert_frame_equal(
        result.portfolio_weights,
        portfolio_weights,
    )

    pd.testing.assert_series_equal(
        result.turnover,
        turnover,
    )

    pd.testing.assert_series_equal(
        result.transaction_costs,
        transaction_costs,
    )