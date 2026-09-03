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
from quantportfolio.analytics.risk_report import (
    calculate_risk_decomposition_report,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)
from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.statistics.covariance import (
    calculate_covariance,
)

def evaluate_backtest(
    result: BacktestResult,
    return_data: ReturnData | None = None,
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
    risk_decomposition = None

    if return_data is not None:
        covariance = calculate_covariance(
            return_data,
        )

        latest_weights = PortfolioWeights(
            weights=(
                result.portfolio_weights
                .iloc[-1]
                .astype(float)
            )
        )

        risk_decomposition = (
            calculate_risk_decomposition_report(
                latest_weights,
                covariance,
            )
        )

    return ResearchResult(
        backtest=result,
        performance=performance,
        trading=trading,
        risk_decomposition=risk_decomposition,
    )