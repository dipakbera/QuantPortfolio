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
    calculate_calmar_ratio,
    calculate_downside_deviation,
    calculate_historical_cvar,
    calculate_historical_var,
    calculate_sharpe_ratio,
    calculate_sortino_ratio,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)


def calculate_performance_summary(
    result: BacktestResult,
    risk_free_rate: float = 0.0,
    observations_per_year: float = 252,
    confidence_level: float = 0.95,
) -> PerformanceSummary:
    """
    Calculate a consolidated net-of-transaction-cost
    performance summary for a backtest.

    Return and risk metrics are calculated from net portfolio
    returns.

    Maximum drawdown is calculated from the net portfolio
    value path.
    """

    if not isinstance(
        result,
        BacktestResult,
    ):
        raise ValueError(
            "Result must be a BacktestResult."
        )

    net_returns = (
        result.net_portfolio_returns
    )

    total_return = calculate_total_return(
        net_returns
    )

    annualized_return = (
        calculate_annualized_return(
            net_returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    annualized_volatility = (
        calculate_annualized_volatility(
            net_returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    sharpe_ratio = calculate_sharpe_ratio(
        net_returns,
        risk_free_rate=risk_free_rate,
        observations_per_year=(
            observations_per_year
        ),
    )

    downside_deviation = (
        calculate_downside_deviation(
            net_returns,
            minimum_acceptable_return=(
                risk_free_rate
            ),
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    sortino_ratio = calculate_sortino_ratio(
        net_returns,
        minimum_acceptable_return=(
            risk_free_rate
        ),
        observations_per_year=(
            observations_per_year
        ),
    )

    maximum_drawdown = (
        calculate_maximum_drawdown(
            result.portfolio_value
        )
    )

    maximum_drawdown_duration = (
        calculate_maximum_drawdown_duration(
            result.portfolio_value
        )
    )

    calmar_ratio = calculate_calmar_ratio(
        net_returns,
        observations_per_year=(
            observations_per_year
        ),
    )

    historical_var = calculate_historical_var(
        net_returns,
        confidence_level=confidence_level,
    )

    historical_cvar = calculate_historical_cvar(
        net_returns,
        confidence_level=confidence_level,
    )

    return PerformanceSummary(
        total_return=total_return,
        annualized_return=annualized_return,
        annualized_volatility=annualized_volatility,
        sharpe_ratio=sharpe_ratio,
        downside_deviation=downside_deviation,
        sortino_ratio=sortino_ratio,
        calmar_ratio=calmar_ratio,
        historical_var=historical_var,
        historical_cvar=historical_cvar,
        maximum_drawdown=maximum_drawdown,
        maximum_drawdown_duration=(
            maximum_drawdown_duration
        ),
    )