import pandas as pd

from quantportfolio.backtesting.results import (
    BacktestResult,
)


def test_backtest_result_stores_backtest_outputs():
    index = pd.date_range(
        "2024-01-01",
        periods=2,
        freq="B",
        tz="UTC",
    )

    portfolio_returns = pd.Series(
        [0.01, 0.02],
        index=index,
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [1_010.0, 1_030.2],
        index=index,
        name="portfolio_value",
    )

    portfolio_weights = pd.DataFrame(
        {
            "AAPL": [0.25, 0.60],
            "MSFT": [0.75, 0.40],
        },
        index=index,
    )

    transaction_costs = pd.Series(
        [0.001, 0.0],
        index=index,
        name="transaction_cost",
    )

    turnover = pd.Series(
        [1.0, 0.0],
        index=index,
        name="turnover",
    )

    result = BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        portfolio_weights=portfolio_weights,
        turnover=turnover,
        transaction_costs=transaction_costs,
    )

    pd.testing.assert_series_equal(
        result.portfolio_returns,
        portfolio_returns,
    )

    pd.testing.assert_series_equal(
        result.portfolio_value,
        portfolio_value,
    )

    pd.testing.assert_series_equal(
        result.transaction_costs,
        transaction_costs,
    )

    pd.testing.assert_series_equal(
        result.turnover,
        turnover,
    )

    pd.testing.assert_frame_equal(
        result.portfolio_weights,
        portfolio_weights,
    )