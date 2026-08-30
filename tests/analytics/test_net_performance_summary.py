import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_total_return,
)
from quantportfolio.analytics.summary import (
    calculate_performance_summary,
)
from quantportfolio.backtesting.capital import (
    calculate_portfolio_value_with_transaction_costs,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)


def _build_result(
    transaction_cost: float,
) -> BacktestResult:
    index = pd.DatetimeIndex(
        [
            "2024-01-02",
            "2024-01-03",
            "2024-01-04",
        ],
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [
            0.10,
            0.05,
            -0.02,
        ],
        index=index,
        name="portfolio_return",
        dtype=float,
    )

    rebalance_index = pd.DatetimeIndex(
        [
            index[0],
        ],
        name="timestamp",
    )

    transaction_costs = pd.Series(
        [
            transaction_cost,
        ],
        index=rebalance_index,
        name="transaction_cost",
        dtype=float,
    )

    portfolio_value = (
        calculate_portfolio_value_with_transaction_costs(
            portfolio_returns=portfolio_returns,
            initial_capital=1_000.0,
            transaction_costs=transaction_costs,
        )
    )

    return BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        portfolio_weights=pd.DataFrame(
            {
                "AAPL": [0.50],
                "MSFT": [0.50],
            },
            index=rebalance_index,
        ),
        transaction_costs=transaction_costs,
        turnover=pd.Series(
            [1.0],
            index=rebalance_index,
            name="turnover",
            dtype=float,
        ),
    )


def test_performance_summary_uses_net_returns():
    result = _build_result(
        transaction_cost=0.001
    )

    summary = calculate_performance_summary(
        result
    )

    expected_total_return = (
        calculate_total_return(
            result.net_portfolio_returns
        )
    )

    gross_total_return = (
        calculate_total_return(
            result.portfolio_returns
        )
    )

    assert summary.total_return == pytest.approx(
        expected_total_return
    )

    assert summary.total_return != pytest.approx(
        gross_total_return
    )


def test_performance_summary_total_return_matches_final_portfolio_value():
    initial_capital = 1_000.0

    result = _build_result(
        transaction_cost=0.001
    )

    summary = calculate_performance_summary(
        result
    )

    return_from_value = (
        result.portfolio_value.iloc[-1]
        / initial_capital
        - 1.0
    )

    assert summary.total_return == pytest.approx(
        return_from_value
    )


def test_zero_transaction_cost_preserves_gross_return_performance():
    result = _build_result(
        transaction_cost=0.0
    )

    summary = calculate_performance_summary(
        result
    )

    gross_total_return = (
        calculate_total_return(
            result.portfolio_returns
        )
    )

    assert summary.total_return == pytest.approx(
        gross_total_return
    )


def test_transaction_cost_reduces_reported_total_return():
    gross_result = _build_result(
        transaction_cost=0.0
    )

    net_result = _build_result(
        transaction_cost=0.001
    )

    gross_summary = (
        calculate_performance_summary(
            gross_result
        )
    )

    net_summary = (
        calculate_performance_summary(
            net_result
        )
    )

    assert (
        net_summary.total_return
        < gross_summary.total_return
    )