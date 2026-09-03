import pandas as pd
import pytest

from quantportfolio.analytics.models import (
    RiskDecompositionReport,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)
from quantportfolio.returns.models import (
    ReturnData,
)


def _build_backtest_result() -> BacktestResult:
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
        [0.01, 0.02, -0.01, 0.015],
        index=index,
        name="portfolio_return",
    )

    portfolio_value = pd.Series(
        [
            1010.0,
            1030.2,
            1019.898,
            1035.19647,
        ],
        index=index,
        name="portfolio_value",
    )

    portfolio_weights = pd.DataFrame(
        {
            "AAPL": [0.80, 0.60],
            "MSFT": [0.20, 0.40],
        },
        index=pd.DatetimeIndex(
            [
                "2024-01-02",
                "2024-01-04",
            ],
            name="timestamp",
        ),
        dtype=float,
    )

    turnover = pd.Series(
        [1.0, 0.20],
        index=portfolio_weights.index,
        name="turnover",
    )

    transaction_costs = pd.Series(
        [0.001, 0.0002],
        index=portfolio_weights.index,
        name="transaction_cost",
    )

    return BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        portfolio_weights=portfolio_weights,
        transaction_costs=transaction_costs,
        turnover=turnover,
    )


def _build_return_data() -> ReturnData:
    frame = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2023-12-01",
                    "2023-12-01",
                    "2023-12-02",
                    "2023-12-02",
                    "2023-12-03",
                    "2023-12-03",
                    "2023-12-04",
                    "2023-12-04",
                ]
            ),
            "symbol": [
                "AAPL",
                "MSFT",
                "AAPL",
                "MSFT",
                "AAPL",
                "MSFT",
                "AAPL",
                "MSFT",
            ],
            "return": [
                0.01,
                0.02,
                -0.01,
                0.015,
                0.02,
                -0.005,
                0.005,
                0.01,
            ],
        }
    )

    return ReturnData(
        frame=frame,
    )


def test_evaluate_backtest_without_return_data_has_no_risk_decomposition():
    result = evaluate_backtest(
        _build_backtest_result(),
    )

    assert result.risk_decomposition is None


def test_evaluate_backtest_with_return_data_creates_risk_decomposition():
    result = evaluate_backtest(
        _build_backtest_result(),
        return_data=_build_return_data(),
    )

    assert isinstance(
        result.risk_decomposition,
        RiskDecompositionReport,
    )


def test_evaluate_backtest_risk_decomposition_uses_latest_weights():
    result = evaluate_backtest(
        _build_backtest_result(),
        return_data=_build_return_data(),
    )

    assert (
        result.risk_decomposition
        .table.loc[
            "AAPL",
            "weight",
        ]
        == pytest.approx(0.60)
    )

    assert (
        result.risk_decomposition
        .table.loc[
            "MSFT",
            "weight",
        ]
        == pytest.approx(0.40)
    )


def test_evaluate_backtest_risk_decomposition_percentage_contributions_sum_to_one():
    result = evaluate_backtest(
        _build_backtest_result(),
        return_data=_build_return_data(),
    )

    assert (
        result.risk_decomposition
        .table[
            "percentage_risk_contribution"
        ]
        .sum()
        == pytest.approx(1.0)
    )


def test_evaluate_backtest_risk_decomposition_preserves_latest_symbol_order():
    result = evaluate_backtest(
        _build_backtest_result(),
        return_data=_build_return_data(),
    )

    assert list(
        result.risk_decomposition.table.index
    ) == [
        "AAPL",
        "MSFT",
    ]