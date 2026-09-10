import pandas as pd

from quantportfolio.research.benchmark import (
    compare_with_benchmark,
)
from quantportfolio.research.models import (
    ResearchReport,
    ResearchResult,
)


def build_research_report(
    research_result: ResearchResult,
    benchmark_returns: pd.Series | None = None,
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
    confidence_level: float = 0.95,
) -> ResearchReport:
    """
    Build a consolidated report from an evaluated portfolio.

    If benchmark returns are supplied, benchmark-relative analytics
    are calculated and included in the report.
    """

    if not isinstance(
        research_result,
        ResearchResult,
    ):
        raise ValueError(
            "Research result must be a ResearchResult."
        )

    benchmark = None

    if benchmark_returns is not None:
        benchmark = compare_with_benchmark(
            research_result,
            benchmark_returns,
            risk_free_rate=risk_free_rate,
            observations_per_year=(
                observations_per_year
            ),
            confidence_level=confidence_level,
        )

    return ResearchReport(
        research=research_result,
        benchmark=benchmark,
        benchmark_returns=(
            benchmark_returns.copy()
            if benchmark_returns is not None
            else None
        ),
    )