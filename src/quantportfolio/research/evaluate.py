from quantportfolio.analytics.summary import (
    calculate_performance_summary,
)
from quantportfolio.analytics.trading import (
    calculate_trading_summary,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.research.models import (
    ResearchResult,
)


def evaluate_backtest(
    result: BacktestResult,
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
) -> ResearchResult:
    """
    Evaluate a completed backtest and return a complete
    research result.

    Performance and trading calculations are delegated to the
    canonical analytics layer.
    """

    if not isinstance(
        result,
        BacktestResult,
    ):
        raise ValueError(
            "Result must be a BacktestResult."
        )

    performance = calculate_performance_summary(
        result,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
    )

    trading = calculate_trading_summary(
        result,
    )

    return ResearchResult(
        backtest=result,
        performance=performance,
        trading=trading,
    )