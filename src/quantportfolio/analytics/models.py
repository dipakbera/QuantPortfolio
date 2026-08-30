from dataclasses import dataclass


@dataclass(frozen=True)
class PerformanceSummary:
    """
    Summary of portfolio performance and risk metrics.
    """

    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    downside_deviation: float
    sortino_ratio: float
    maximum_drawdown: float


@dataclass(frozen=True)
class TradingSummary:
    """
    Summary of portfolio trading activity.
    """

    total_turnover: float
    average_turnover: float
    total_transaction_costs: float


@dataclass(frozen=True)
class PortfolioReport:
    """
    Consolidated analytical report for a portfolio backtest.
    """

    performance: PerformanceSummary
    trading: TradingSummary