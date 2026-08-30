import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_total_return,
)
from quantportfolio.backtesting.capital import (
    calculate_portfolio_value_with_transaction_costs,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.research.benchmark import (
    compare_with_benchmark,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)


def _build_backtest_result(
    transaction_cost: float,
) -> BacktestResult:
    index = pd.DatetimeIndex(
        [
            "2024-01-02",
            "2024-01-03",
            "2024-01-04",
            "2024-01-05",
        ],
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [
            0.02,
            0.01,
            -0.01,
            0.03,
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


def _build_benchmark_returns() -> pd.Series:
    return pd.Series(
        [
            0.01,
            0.005,
            -0.005,
            0.015,
        ],
        index=pd.DatetimeIndex(
            [
                "2024-01-02",
                "2024-01-03",
                "2024-01-04",
                "2024-01-05",
            ],
            name="timestamp",
        ),
        name="benchmark_return",
        dtype=float,
    )


def test_benchmark_comparison_uses_net_portfolio_returns():
    backtest = _build_backtest_result(
        transaction_cost=0.001
    )

    research_result = evaluate_backtest(
        backtest
    )

    comparison = compare_with_benchmark(
        research_result=research_result,
        benchmark_returns=_build_benchmark_returns(),
    )

    expected_portfolio_return = (
        calculate_total_return(
            backtest.net_portfolio_returns
        )
    )

    gross_portfolio_return = (
        calculate_total_return(
            backtest.portfolio_returns
        )
    )

    assert (
        comparison.portfolio_performance.total_return
        == pytest.approx(
            expected_portfolio_return
        )
    )

    assert (
        comparison.portfolio_performance.total_return
        != pytest.approx(
            gross_portfolio_return
        )
    )


def test_benchmark_excess_return_is_net_of_transaction_costs():
    backtest = _build_backtest_result(
        transaction_cost=0.001
    )

    research_result = evaluate_backtest(
        backtest
    )

    benchmark_returns = (
        _build_benchmark_returns()
    )

    comparison = compare_with_benchmark(
        research_result=research_result,
        benchmark_returns=benchmark_returns,
    )

    expected_excess_return = (
        calculate_total_return(
            backtest.net_portfolio_returns
        )
        - calculate_total_return(
            benchmark_returns
        )
    )

    assert (
        comparison.excess_total_return
        == pytest.approx(
            expected_excess_return
        )
    )


def test_zero_cost_benchmark_comparison_matches_gross_returns():
    backtest = _build_backtest_result(
        transaction_cost=0.0
    )

    research_result = evaluate_backtest(
        backtest
    )

    comparison = compare_with_benchmark(
        research_result=research_result,
        benchmark_returns=_build_benchmark_returns(),
    )

    expected = calculate_total_return(
        backtest.portfolio_returns
    )

    assert (
        comparison.portfolio_performance.total_return
        == pytest.approx(expected)
    )


def test_transaction_costs_reduce_relative_performance():
    gross_backtest = _build_backtest_result(
        transaction_cost=0.0
    )

    net_backtest = _build_backtest_result(
        transaction_cost=0.001
    )

    benchmark_returns = (
        _build_benchmark_returns()
    )

    gross_comparison = compare_with_benchmark(
        research_result=evaluate_backtest(
            gross_backtest
        ),
        benchmark_returns=benchmark_returns,
    )

    net_comparison = compare_with_benchmark(
        research_result=evaluate_backtest(
            net_backtest
        ),
        benchmark_returns=benchmark_returns,
    )

    assert (
        net_comparison.excess_total_return
        < gross_comparison.excess_total_return
    )