import pandas as pd
import pytest

from quantportfolio.analytics.models import (
    PerformanceSummary,
)
from quantportfolio.analytics.summary import (
    calculate_performance_summary,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_total_return,
)

def test_calculate_performance_summary_combines_metrics():
    index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-02",
            "2024-01-03",
            "2024-01-04",
        ],
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [0.01, 0.02, -0.01, 0.03],
        index=index,
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [1010.0, 1030.2, 1019.898, 1050.49494],
        index=index,
        name="portfolio_value",
    )

    portfolio_weights = pd.DataFrame(
        {
            "AAPL": [0.50],
            "MSFT": [0.50],
        },
        index=pd.DatetimeIndex(
            ["2024-01-01"],
            name="timestamp",
        ),
    )

    turnover = pd.Series(
        [1.0],
        index=pd.DatetimeIndex(
            ["2024-01-01"],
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
        portfolio_weights=portfolio_weights,
        turnover=turnover,
        transaction_costs=transaction_costs,
    )

    observations_per_year = 12

    summary = calculate_performance_summary(
        result,
        observations_per_year=(
            observations_per_year
        ),
    )

    assert isinstance(
        summary,
        PerformanceSummary,
    )

    expected_total_return = calculate_total_return(
        result.net_portfolio_returns
    )

    expected_annualized_return = (
        calculate_annualized_return(
            result.net_portfolio_returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    assert summary.total_return == pytest.approx(
        expected_total_return
    )

    assert summary.annualized_return > 0
    assert summary.annualized_return == pytest.approx(
        expected_annualized_return
    )
    assert summary.annualized_volatility > 0
    assert summary.sharpe_ratio != 0
    assert summary.maximum_drawdown < 0
    assert summary.annualized_volatility > 0.0
    assert summary.maximum_drawdown < 0.0

    assert (
            summary.historical_cvar
            >= summary.historical_var
    )