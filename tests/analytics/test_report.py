import pandas as pd
import pytest

from quantportfolio.analytics.models import (
    PerformanceSummary,
    PortfolioReport,
    TradingSummary,
)
from quantportfolio.analytics.report import (
    calculate_portfolio_report,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.analytics.performance import (
    calculate_total_return,
)

def test_calculate_portfolio_report_combines_performance_and_trading():
    return_index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-02",
            "2024-01-03",
            "2024-01-04",
        ],
        name="timestamp",
    )

    rebalance_index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-03",
        ],
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [0.01, 0.02, -0.01, 0.03],
        index=return_index,
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [1010.0, 1030.2, 1019.898, 1050.49494],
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
        transaction_costs=transaction_costs,
        turnover=turnover,
    )

    report = calculate_portfolio_report(
        result,
    )

    assert isinstance(
        report,
        PortfolioReport,
    )

    assert isinstance(
        report.performance,
        PerformanceSummary,
    )

    assert isinstance(
        report.trading,
        TradingSummary,
    )

    expected_total_return = calculate_total_return(
        result.net_portfolio_returns
    )

    assert report.performance.total_return == pytest.approx(
        expected_total_return
    )

    assert report.performance.annualized_return > 0
    assert report.performance.annualized_volatility > 0
    assert report.performance.sharpe_ratio != 0

    assert report.performance.maximum_drawdown < 0

    assert report.trading.total_turnover == pytest.approx(
        1.20
    )

    assert report.trading.average_turnover == pytest.approx(
        0.60
    )

    assert report.trading.total_transaction_costs == pytest.approx(
        0.0012
    )