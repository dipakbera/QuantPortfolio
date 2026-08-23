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
    maximum_drawdown: float