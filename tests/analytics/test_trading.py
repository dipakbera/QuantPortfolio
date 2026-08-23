import pandas as pd
import pytest

from quantportfolio.analytics.models import (
    TradingSummary,
)
from quantportfolio.analytics.trading import (
    calculate_trading_summary,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)


def test_calculate_trading_summary():
    return_index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-02",
        ],
        name="timestamp",
    )

    rebalance_index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-02",
        ],
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [0.01, 0.02],
        index=return_index,
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [1010.0, 1030.2],
        index=return_index,
        name="portfolio_value",
    )

    portfolio_weights = pd.DataFrame(
        {
            "AAPL": [0.50, 0.60],
            "MSFT": [0.50, 0.40],
        },
        index=rebalance_index,
    )

    turnover = pd.Series(
        [1.0, 0.20],
        index=rebalance_index,
        name="turnover",
    )

    transaction_costs = pd.Series(
        [0.001, 0.0002],
        index=rebalance_index,
        name="transaction_cost",
    )

    result = BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        portfolio_weights=portfolio_weights,
        turnover=turnover,
        transaction_costs=transaction_costs,
    )

    summary = calculate_trading_summary(result)

    assert isinstance(
        summary,
        TradingSummary,
    )

    assert summary.total_turnover == pytest.approx(
        1.20
    )

    assert summary.average_turnover == pytest.approx(
        0.60
    )

    assert summary.total_transaction_costs == pytest.approx(
        0.0012
    )