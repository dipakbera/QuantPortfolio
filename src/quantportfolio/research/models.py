from dataclasses import dataclass

import pandas as pd

from quantportfolio.analytics.models import (
    PerformanceSummary,
    RiskDecompositionReport,
    TradingSummary,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)


@dataclass(frozen=True)
class ResearchResult:
    """
    Complete research output for a backtested portfolio.
    """

    backtest: BacktestResult
    performance: PerformanceSummary
    trading: TradingSummary
    risk_decomposition: RiskDecompositionReport | None = None


@dataclass(frozen=True)
class StrategyComparisonResult:
    """
    Research results for multiple portfolio strategies.

    results:
        Individual research results keyed by strategy name.

    comparison:
        Tabular summary containing performance, risk, turnover,
        and transaction-cost metrics for each strategy.
    """

    results: dict[str, ResearchResult]
    comparison: pd.DataFrame


@dataclass(frozen=True)
class BenchmarkComparisonResult:
    """
    Comparison of a backtested portfolio with a benchmark over
    their common observation period.
    """

    portfolio_performance: PerformanceSummary
    benchmark_performance: PerformanceSummary
    excess_total_return: float
    tracking_error: float
    information_ratio: float
    alpha: float
    beta: float

@dataclass(frozen=True)
class ResearchReport:
    """
    Consolidated report for a portfolio research workflow.

    research:
        Core backtest, performance, trading, and risk-decomposition
        results.

    benchmark:
        Optional benchmark comparison.

    benchmark_returns:
        Optional benchmark return series retained for downstream
        reporting and visualization.
    """

    research: ResearchResult
    benchmark: BenchmarkComparisonResult | None = None
    benchmark_returns: pd.Series | None = None