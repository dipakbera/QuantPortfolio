import pandas as pd

from quantportfolio.analytics.benchmark import (
    align_portfolio_and_benchmark_returns,
    calculate_alpha,
    calculate_beta,
    calculate_information_ratio,
    calculate_tracking_error,
)
from quantportfolio.analytics.models import (
    PerformanceSummary,
)
from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
    calculate_maximum_drawdown_duration,
    calculate_total_return,
)
from quantportfolio.analytics.risk import (
    calculate_annualized_volatility,
    calculate_downside_deviation,
    calculate_sharpe_ratio,
    calculate_sortino_ratio,
    calculate_calmar_ratio,
    calculate_historical_var,
    calculate_historical_cvar,
)
from quantportfolio.research.models import (
    BenchmarkComparisonResult,
    ResearchResult,
)


def _build_wealth_index(
    returns: pd.Series,
) -> pd.Series:
    """
    Build a normalized wealth index from periodic returns.
    """

    if (returns <= -1.0).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    wealth = (
        1.0 + returns
    ).cumprod()

    wealth.name = "portfolio_value"

    return wealth


def _calculate_performance(
    returns: pd.Series,
    risk_free_rate: float,
    observations_per_year: int,
    confidence_level: float,
) -> PerformanceSummary:
    """
    Calculate performance metrics for an aligned return series.
    """

    wealth = _build_wealth_index(
        returns
    )

    downside_deviation = (
        calculate_downside_deviation(
            returns,
            minimum_acceptable_return=(
                risk_free_rate
            ),
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    sortino_ratio = calculate_sortino_ratio(
        returns,
        minimum_acceptable_return=(
            risk_free_rate
        ),
        observations_per_year=(
            observations_per_year
        ),
    )

    calmar_ratio = calculate_calmar_ratio(
        returns,
        observations_per_year=(
            observations_per_year
        ),
    )

    maximum_drawdown_duration = (
        calculate_maximum_drawdown_duration(
            wealth
        )
    )

    historical_var = calculate_historical_var(
        returns,
        confidence_level=confidence_level,
    )

    historical_cvar = calculate_historical_cvar(
        returns,
        confidence_level=confidence_level,
    )

    return PerformanceSummary(
        total_return=calculate_total_return(
            returns
        ),
        annualized_return=calculate_annualized_return(
            returns,
            observations_per_year=(
                observations_per_year
            ),
        ),
        annualized_volatility=(
            calculate_annualized_volatility(
                returns,
                observations_per_year=(
                    observations_per_year
                ),
            )
        ),
        sharpe_ratio=calculate_sharpe_ratio(
            returns,
            risk_free_rate=risk_free_rate,
            observations_per_year=(
                observations_per_year
            ),
        ),
        downside_deviation=downside_deviation,
        sortino_ratio=sortino_ratio,
        calmar_ratio=calmar_ratio,
        historical_var=historical_var,
        historical_cvar=historical_cvar,
        maximum_drawdown=(
            calculate_maximum_drawdown(
                wealth
            )
        ),
        maximum_drawdown_duration=(
            maximum_drawdown_duration
        ),
    )


def compare_with_benchmark(
    research_result: ResearchResult,
    benchmark_returns: pd.Series,
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
    confidence_level: float = 0.95,
) -> BenchmarkComparisonResult:
    """
    Compare a backtested portfolio with benchmark returns.

    Portfolio performance is measured net of transaction costs.

    Portfolio and benchmark returns are aligned to common
    timestamps before all metrics are calculated.
    """

    if not isinstance(
        research_result,
        ResearchResult,
    ):
        raise ValueError(
            "Research result must be a ResearchResult."
        )

    (
        aligned_portfolio,
        aligned_benchmark,
    ) = align_portfolio_and_benchmark_returns(
        research_result.backtest.net_portfolio_returns,
        benchmark_returns,
    )

    if len(aligned_portfolio) < 2:
        raise ValueError(
            "Benchmark comparison requires at least "
            "two overlapping observations."
        )

    portfolio_performance = _calculate_performance(
        aligned_portfolio,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
        confidence_level=confidence_level,
    )

    benchmark_performance = _calculate_performance(
        aligned_benchmark,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
        confidence_level=confidence_level,
    )

    tracking_error = calculate_tracking_error(
        aligned_portfolio,
        aligned_benchmark,
        observations_per_year=(
            observations_per_year
        ),
    )

    information_ratio = calculate_information_ratio(
        aligned_portfolio,
        aligned_benchmark,
        observations_per_year=(
            observations_per_year
        ),
    )

    beta = calculate_beta(
        aligned_portfolio,
        aligned_benchmark,
    )

    alpha = calculate_alpha(
        aligned_portfolio,
        aligned_benchmark,
        risk_free_rate=risk_free_rate,
        observations_per_year=(
            observations_per_year
        ),
    )

    excess_total_return = float(
        portfolio_performance.total_return
        - benchmark_performance.total_return
    )

    return BenchmarkComparisonResult(
        portfolio_performance=(
            portfolio_performance
        ),
        benchmark_performance=(
            benchmark_performance
        ),
        excess_total_return=(
            excess_total_return
        ),
        tracking_error=tracking_error,
        information_ratio=information_ratio,
        alpha=alpha,
        beta=beta,
    )