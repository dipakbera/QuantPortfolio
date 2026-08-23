from quantportfolio.analytics.models import (
    PerformanceSummary,
    TradingSummary,
)
from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
    calculate_total_return,
)
from quantportfolio.analytics.risk import (
    calculate_annualized_volatility,
    calculate_sharpe_ratio,
)
from quantportfolio.backtesting.results import BacktestResult

from quantportfolio.research.models import ResearchResult


def calculate_performance_summary(
    result: BacktestResult,
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
) -> PerformanceSummary:
    """
    Calculate performance and risk metrics from a backtest.
    """

    return PerformanceSummary(
        total_return=calculate_total_return(
            result.portfolio_returns
        ),
        annualized_return=calculate_annualized_return(
            result.portfolio_returns
        ),
        annualized_volatility=calculate_annualized_volatility(
            result.portfolio_returns,
            observations_per_year,
        ),
        sharpe_ratio=calculate_sharpe_ratio(
            result.portfolio_returns,
            risk_free_rate=risk_free_rate,
            observations_per_year=observations_per_year,
        ),
        maximum_drawdown=calculate_maximum_drawdown(
            result.portfolio_value
        ),
    )


def calculate_trading_summary(
    result: BacktestResult,
) -> TradingSummary:
    """
    Calculate trading activity metrics from a backtest.
    """

    return TradingSummary(
        total_turnover=float(
            result.turnover.sum()
        ),
        average_turnover=float(
            result.turnover.mean()
        ),
        total_transaction_costs=float(
            result.transaction_costs.sum()
        ),
    )


def evaluate_backtest(
    result: BacktestResult,
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
) -> ResearchResult:
    """
    Evaluate a completed backtest and return a complete
    research result.
    """

    performance = calculate_performance_summary(
        result,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
    )

    trading = calculate_trading_summary(result)

    return ResearchResult(
        backtest=result,
        performance=performance,
        trading=trading,
    )