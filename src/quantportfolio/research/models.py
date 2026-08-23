from dataclasses import dataclass

from quantportfolio.analytics.models import (
    PerformanceSummary,
    TradingSummary,
)
from quantportfolio.backtesting.results import BacktestResult


@dataclass(frozen=True)
class ResearchResult:
    """
    Complete research output for a backtested portfolio.
    """

    backtest: BacktestResult
    performance: PerformanceSummary
    trading: TradingSummary