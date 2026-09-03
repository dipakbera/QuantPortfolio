import pandas as pd

from quantportfolio.analytics.models import (
    PerformanceSummary,
    RiskDecompositionReport,
    TradingSummary,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.research.models import (
    BenchmarkComparisonResult,
    ResearchReport,
    ResearchResult,
)
from quantportfolio.research.tables import (
    build_benchmark_table,
    build_performance_table,
    build_risk_decomposition_table,
    build_trading_table,
)


def _build_backtest_result() -> BacktestResult:
    index = pd.DatetimeIndex(
        [
            "2024-01-01",
            "2024-01-02",
        ],
        name="timestamp",
    )

    return BacktestResult(
        portfolio_returns=pd.Series(
            [0.01, -0.005],
            index=index,
            name="portfolio_return",
        ),
        portfolio_value=pd.Series(
            [1010.0, 1004.95],
            index=index,
            name="portfolio_value",
        ),
        portfolio_weights=pd.DataFrame(
            {
                "AAPL": [0.60],
                "MSFT": [0.40],
            },
            index=pd.DatetimeIndex(
                ["2024-01-01"],
                name="timestamp",
            ),
        ),
        transaction_costs=pd.Series(
            [0.0],
            index=pd.DatetimeIndex(
                ["2024-01-01"],
                name="timestamp",
            ),
            name="transaction_cost",
        ),
        turnover=pd.Series(
            [1.0],
            index=pd.DatetimeIndex(
                ["2024-01-01"],
                name="timestamp",
            ),
            name="turnover",
        ),
    )


def _build_performance_summary() -> PerformanceSummary:
    return PerformanceSummary(
        total_return=0.10,
        annualized_return=0.12,
        annualized_volatility=0.18,
        sharpe_ratio=0.65,
        downside_deviation=0.11,
        sortino_ratio=0.90,
        calmar_ratio=0.80,
        historical_var=0.03,
        historical_cvar=0.05,
        maximum_drawdown=-0.15,
        maximum_drawdown_duration=8,
    )


def _build_trading_summary() -> TradingSummary:
    return TradingSummary(
        total_turnover=1.20,
        average_turnover=0.30,
        total_transaction_costs=0.002,
    )


def _build_risk_decomposition_report() -> RiskDecompositionReport:
    table = pd.DataFrame(
        {
            "weight": [
                0.60,
                0.40,
            ],
            "marginal_risk_contribution": [
                0.12,
                0.10,
            ],
            "component_risk_contribution": [
                0.072,
                0.040,
            ],
            "percentage_risk_contribution": [
                0.642857142857,
                0.357142857143,
            ],
        },
        index=pd.Index(
            [
                "AAPL",
                "MSFT",
            ],
            name="symbol",
        ),
    )

    return RiskDecompositionReport(
        portfolio_volatility=0.112,
        table=table,
    )


def _build_research_result(
    include_risk_decomposition: bool = True,
) -> ResearchResult:
    risk_decomposition = (
        _build_risk_decomposition_report()
        if include_risk_decomposition
        else None
    )

    return ResearchResult(
        backtest=_build_backtest_result(),
        performance=_build_performance_summary(),
        trading=_build_trading_summary(),
        risk_decomposition=risk_decomposition,
    )


def _build_benchmark_comparison() -> BenchmarkComparisonResult:
    return BenchmarkComparisonResult(
        portfolio_performance=(
            _build_performance_summary()
        ),
        benchmark_performance=(
            PerformanceSummary(
                total_return=0.08,
                annualized_return=0.09,
                annualized_volatility=0.15,
                sharpe_ratio=0.55,
                downside_deviation=0.09,
                sortino_ratio=0.75,
                calmar_ratio=0.60,
                historical_var=0.025,
                historical_cvar=0.04,
                maximum_drawdown=-0.12,
                maximum_drawdown_duration=6,
            )
        ),
        excess_total_return=0.02,
        tracking_error=0.07,
        information_ratio=0.30,
        alpha=0.015,
        beta=0.95,
    )


def test_build_performance_table_contains_expected_metrics():
    report = ResearchReport(
        research=_build_research_result(),
    )

    result = build_performance_table(
        report
    )

    assert list(result.columns) == [
        "value",
    ]

    assert list(result.index) == [
        "total_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "downside_deviation",
        "sortino_ratio",
        "calmar_ratio",
        "historical_var",
        "historical_cvar",
        "maximum_drawdown",
        "maximum_drawdown_duration",
    ]


def test_build_trading_table_contains_expected_metrics():
    report = ResearchReport(
        research=_build_research_result(),
    )

    result = build_trading_table(
        report
    )

    assert list(result.index) == [
        "total_turnover",
        "average_turnover",
        "total_transaction_costs",
    ]

    assert list(result.columns) == [
        "value",
    ]


def test_build_risk_decomposition_table_preserves_symbols():
    report = ResearchReport(
        research=_build_research_result(),
    )

    result = build_risk_decomposition_table(
        report
    )

    assert result is not None

    assert list(result.index) == [
        "AAPL",
        "MSFT",
    ]

    assert result.index.name == "symbol"


def test_build_risk_decomposition_table_returns_copy():
    report = ResearchReport(
        research=_build_research_result(),
    )

    source_table = (
        report.research
        .risk_decomposition
        .table
    )

    result = build_risk_decomposition_table(
        report
    )

    assert result is not source_table

    pd.testing.assert_frame_equal(
        result,
        source_table,
    )


def test_build_risk_decomposition_table_returns_none_when_unavailable():
    report = ResearchReport(
        research=_build_research_result(
            include_risk_decomposition=False,
        ),
    )

    result = build_risk_decomposition_table(
        report
    )

    assert result is None


def test_build_benchmark_table_contains_relative_metrics():
    report = ResearchReport(
        research=_build_research_result(),
        benchmark=_build_benchmark_comparison(),
    )

    result = build_benchmark_table(
        report
    )

    assert result is not None

    assert list(result.index) == [
        "excess_total_return",
        "tracking_error",
        "information_ratio",
        "alpha",
        "beta",
    ]

    assert list(result.columns) == [
        "value",
    ]


def test_build_benchmark_table_returns_none_when_unavailable():
    report = ResearchReport(
        research=_build_research_result(),
        benchmark=None,
    )

    result = build_benchmark_table(
        report
    )

    assert result is None