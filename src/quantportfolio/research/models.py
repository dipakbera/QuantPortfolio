from dataclasses import dataclass

import pandas as pd

from quantportfolio.analytics.models import (
    PerformanceSummary,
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

    portfolio_performance:
        Performance and risk metrics for the portfolio over the
        aligned comparison period.

    benchmark_performance:
        Performance and risk metrics for the benchmark over the
        same aligned comparison period.

    excess_total_return:
        Portfolio compounded total return minus benchmark
        compounded total return.

    tracking_error:
        Annualized volatility of periodic active returns.

    information_ratio:
        Annualized mean active return divided by annualized
        tracking error.
    """

    portfolio_performance: PerformanceSummary
    benchmark_performance: PerformanceSummary
    excess_total_return: float
    tracking_error: float
    information_ratio: float