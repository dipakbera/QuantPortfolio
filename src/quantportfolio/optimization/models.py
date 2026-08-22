from dataclasses import dataclass

import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights


@dataclass(frozen=True)
class PortfolioConstraints:
    """
    Investment-mandate constraints for a portfolio.

    Fully invested and long-only are always required.
    Symbol-indexed lower and upper bounds are optional.
    """
    lower_bounds: pd.Series | None = None
    upper_bounds: pd.Series | None = None

@dataclass(frozen=True)
class OptimizationResult:
    """
    Standardized result returned by a portfolio optimizer.
    """
    portfolio_weights: PortfolioWeights
    objective_value: float
    success: bool
    status: int
    message: str
    iterations: int

@dataclass(frozen=True)
class EfficientFrontierPoint:
    """
    One optimized portfolio on the efficient frontier.
    """
    target_return: float
    expected_return: float
    volatility: float
    optimization_result: OptimizationResult


@dataclass(frozen=True)
class EfficientFrontier:
    """
    Ordered efficient-frontier portfolios from lowest to highest return.
    """
    points: tuple[EfficientFrontierPoint, ...]