import pandas as pd
import pytest

from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.backtesting.engine import (
    run_backtest,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)
from quantportfolio.research.models import (
    BenchmarkComparisonResult,
    ResearchReport,
)
from quantportfolio.research.report import (
    build_research_report,
)
from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=12,
        freq="B",
    )

    rows = []

    for index, timestamp in enumerate(
        timestamps
    ):
        rows.extend(
            [
                {
                    "timestamp": timestamp,
                    "symbol": "AAPL",
                    "return": (
                        0.01
                        if index % 2 == 0
                        else -0.004
                    ),
                },
                {
                    "timestamp": timestamp,
                    "symbol": "MSFT",
                    "return": (
                        0.006
                        if index % 3 != 0
                        else -0.003
                    ),
                },
            ]
        )

    return ReturnData(
        frame=pd.DataFrame(rows)
    )


def _build_research_result():
    return_data = _build_return_data()

    config = BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=5,
        rebalance_interval=2,
        transaction_cost_rate=0.0,
    )

    backtest = run_backtest(
        return_data=return_data,
        config=config,
        strategy=EqualWeightStrategy(),
    )

    research = evaluate_backtest(
        backtest,
        return_data=return_data,
    )

    return research


def test_build_research_report_returns_structured_result():
    research = _build_research_result()

    result = build_research_report(
        research
    )

    assert isinstance(
        result,
        ResearchReport,
    )


def test_build_research_report_preserves_research_result():
    research = _build_research_result()

    result = build_research_report(
        research
    )

    assert result.research is research


def test_build_research_report_has_no_benchmark_when_not_supplied():
    research = _build_research_result()

    result = build_research_report(
        research
    )

    assert result.benchmark is None


def test_build_research_report_adds_benchmark_comparison():
    research = _build_research_result()

    index = (
        research.backtest
        .net_portfolio_returns.index
    )

    benchmark_values = [
        0.002 if i % 3 != 0 else -0.001
        for i in range(len(index))
    ]

    benchmark = pd.Series(
        benchmark_values,
        index=index,
        name="benchmark_return",
        dtype=float,
    )

    result = build_research_report(
        research,
        benchmark_returns=benchmark,
    )

    assert isinstance(
        result.benchmark,
        BenchmarkComparisonResult,
    )


def test_build_research_report_rejects_invalid_research_result():
    with pytest.raises(
        ValueError,
        match="Research result must be a ResearchResult",
    ):
        build_research_report(
            object()
        )

def test_build_research_report_preserves_benchmark_returns():
    research = _build_research_result()

    index = (
        research.backtest
        .net_portfolio_returns.index
    )

    benchmark_returns = pd.Series(
        [
            0.002 if i % 3 != 0 else -0.001
            for i in range(len(index))
        ],
        index=index,
        name="benchmark_return",
        dtype=float,
    )

    result = build_research_report(
        research,
        benchmark_returns=benchmark_returns,
    )

    assert (
        result.benchmark_returns
        is not None
    )

    pd.testing.assert_series_equal(
        result.benchmark_returns,
        benchmark_returns,
    )


def test_build_research_report_copies_benchmark_returns():
    research = _build_research_result()

    index = (
        research.backtest
        .net_portfolio_returns.index
    )

    benchmark_returns = pd.Series(
        [
            0.002 if i % 3 != 0 else -0.001
            for i in range(len(index))
        ],
        index=index,
        name="benchmark_return",
        dtype=float,
    )

    result = build_research_report(
        research,
        benchmark_returns=benchmark_returns,
    )

    assert (
        result.benchmark_returns
        is not benchmark_returns
    )


def test_build_research_report_has_no_benchmark_returns_when_not_supplied():
    research = _build_research_result()

    result = build_research_report(
        research
    )

    assert (
        result.benchmark_returns
        is None
    )