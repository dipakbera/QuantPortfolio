from quantportfolio.analytics.models import (
    PerformanceSummary,
    PortfolioReport,
    TradingSummary,
)
from quantportfolio.analytics.summary import (
    calculate_performance_summary,
)
from quantportfolio.analytics.trading import (
    calculate_trading_summary,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)


def calculate_portfolio_report(
    result: BacktestResult,
    risk_free_rate: float = 0.0,
    observations_per_year: float = 252,
) -> PortfolioReport:
    """
    Calculate a consolidated analytical report for a backtest.

    The report combines performance/risk metrics with trading
    activity metrics.
    """
    if not isinstance(result, BacktestResult):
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

    return PortfolioReport(
        performance=performance,
        trading=trading,
    )