import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_total_return,
)
from quantportfolio.backtesting.results import BacktestResult
from quantportfolio.research.evaluate import (
    calculate_performance_summary,
    calculate_trading_summary,
    evaluate_backtest,
)


@pytest.fixture
def backtest_result():
    portfolio_returns = pd.Series(
        [0.01, 0.02, -0.01, 0.03],
        index=pd.date_range(
            "2024-01-01",
            periods=4,
            freq="B",
        ),
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [101.0, 103.02, 101.9898, 105.049494],
        index=portfolio_returns.index,
        name="portfolio_value",
    )

    rebalance_index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-03",
        ],
        name="timestamp",
    )

    portfolio_weights = pd.DataFrame(
        {
            "AAPL": [0.60, 0.70],
            "MSFT": [0.40, 0.30],
        },
        index=rebalance_index,
    )

    turnover = pd.Series(
        [1.0, 0.10],
        index=rebalance_index,
        name="turnover",
    )

    transaction_costs = pd.Series(
        [0.001, 0.0001],
        index=rebalance_index,
        name="transaction_cost",
    )

    return BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        portfolio_weights=portfolio_weights,
        turnover=turnover,
        transaction_costs=transaction_costs,
    )


def test_calculate_performance_summary(
    backtest_result,
):
    result = calculate_performance_summary(
        backtest_result,
        risk_free_rate=0.0,
        observations_per_year=252,
    )

    expected_total_return = calculate_total_return(
        backtest_result.net_portfolio_returns
    )

    assert result.total_return == pytest.approx(
        expected_total_return
    )

    assert result.annualized_return > 0.0

    assert result.annualized_volatility > 0.0

    assert result.sharpe_ratio != 0.0

    assert result.maximum_drawdown < 0.0


def test_calculate_performance_summary_respects_risk_free_rate(
    backtest_result,
):
    zero_rf = calculate_performance_summary(
        backtest_result,
        risk_free_rate=0.0,
    )

    positive_rf = calculate_performance_summary(
        backtest_result,
        risk_free_rate=0.05,
    )

    assert (
        positive_rf.sharpe_ratio
        < zero_rf.sharpe_ratio
    )


def test_calculate_trading_summary(
    backtest_result,
):
    result = calculate_trading_summary(
        backtest_result
    )

    assert result.total_turnover == pytest.approx(
        1.10
    )

    assert result.average_turnover == pytest.approx(
        0.55
    )

    assert (
        result.total_transaction_costs
        == pytest.approx(0.0011)
    )


def test_evaluate_backtest(
    backtest_result,
):
    result = evaluate_backtest(
        backtest_result
    )

    expected_total_return = calculate_total_return(
        backtest_result.net_portfolio_returns
    )

    assert result.backtest is backtest_result

    assert (
        result.performance.total_return
        == pytest.approx(
            expected_total_return
        )
    )

    assert (
        result.performance.annualized_volatility
        > 0.0
    )

    assert (
        result.trading.total_turnover
        == pytest.approx(1.10)
    )

    assert (
        result.trading.total_transaction_costs
        == pytest.approx(0.0011)
    )