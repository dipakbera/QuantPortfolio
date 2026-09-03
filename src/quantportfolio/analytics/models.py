from dataclasses import dataclass
import pandas as pd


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
    calmar_ratio: float
    historical_var: float
    historical_cvar: float
    maximum_drawdown: float
    maximum_drawdown_duration: int


@dataclass(frozen=True)
class RiskDecomposition:
    """
    Structured asset-level portfolio risk decomposition.
    """

    portfolio_volatility: float
    marginal_contributions: pd.Series
    component_contributions: pd.Series
    percentage_contributions: pd.Series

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

@dataclass(frozen=True)
class RiskDecompositionReport:
    """
    Reporting-friendly asset-level portfolio risk decomposition.
    """

    portfolio_volatility: float
    table: pd.DataFrame