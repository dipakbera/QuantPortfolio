from numbers import Real

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from quantportfolio.optimization.constraints import (
    validate_portfolio_constraints,
)
from quantportfolio.optimization._utilities import (
    align_mean_returns,
    build_feasible_initial_weights,
    validate_covariance_matrix,
)
from quantportfolio.optimization.models import (
    OptimizationResult,
    PortfolioConstraints,
)
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)
from quantportfolio.portfolio.models import PortfolioWeights


def align_mean_returns(
    mean_returns: pd.Series,
    symbols: pd.Index,
) -> pd.Series:
    """
    Validate and align expected returns to optimization symbols.
    """
    if not mean_returns.index.is_unique:
        raise ValueError(
            "Mean-return symbols must be unique."
        )

    if not pd.api.types.is_numeric_dtype(mean_returns):
        raise ValueError(
            "Mean returns must be numeric."
        )

    if mean_returns.isna().any():
        raise ValueError(
            "Mean returns cannot contain missing values."
        )

    if not np.isfinite(mean_returns.to_numpy(dtype=float)).all():
        raise ValueError(
            "Mean returns must be finite."
        )

    if (
        not symbols.isin(mean_returns.index).all()
        or not mean_returns.index.isin(symbols).all()
    ):
        raise ValueError(
            "Mean-return and covariance symbols must match."
        )

    return mean_returns.reindex(symbols)


def optimize_maximum_sharpe(
    mean_returns: pd.Series,
    covariance_matrix: pd.DataFrame,
    constraints: PortfolioConstraints,
    risk_free_rate: float = 0.0,
    tolerance: float = 1e-12,
) -> OptimizationResult:
    """
    Find the constrained portfolio with maximum Sharpe ratio.
    """
    if (
        not isinstance(risk_free_rate, Real)
        or isinstance(risk_free_rate, bool)
        or not np.isfinite(risk_free_rate)
    ):
        raise ValueError(
            "Risk-free rate must be a finite numeric value."
        )

    aligned_covariance = validate_covariance_matrix(
        covariance_matrix,
        tolerance=tolerance,
    )
    symbols = aligned_covariance.index
    aligned_mean_returns = align_mean_returns(
        mean_returns,
        symbols,
    )

    covariance = aligned_covariance.to_numpy(dtype=float)
    excess_returns = (
        aligned_mean_returns.to_numpy(dtype=float) - risk_free_rate
    )

    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        constraints,
        tolerance=tolerance,
    )
    initial_weights = build_feasible_initial_weights(
        scipy_constraints,
        tolerance=tolerance,
    )

    def negative_sharpe_ratio(weights: np.ndarray) -> float:
        variance = float(weights @ covariance @ weights)

        if variance <= tolerance:
            return np.inf

        excess_portfolio_return = float(weights @ excess_returns)

        return -excess_portfolio_return / np.sqrt(variance)

    result = minimize(
        fun=negative_sharpe_ratio,
        x0=initial_weights,
        method="SLSQP",
        bounds=scipy_constraints.bounds,
        constraints=[scipy_constraints.fully_invested],
        options={
            "ftol": tolerance,
            "maxiter": 1_000,
        },
    )

    if not result.success:
        raise RuntimeError(
            "Maximum-Sharpe optimization failed: "
            f"{result.message}"
        )

    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            result.x,
            index=symbols,
            dtype=float,
        )
    )

    validate_portfolio_constraints(
        portfolio_weights.weights,
        constraints,
        tolerance=tolerance,
    )

    return OptimizationResult(
        portfolio_weights=portfolio_weights,
        objective_value=float(-result.fun),
        success=bool(result.success),
        status=int(result.status),
        message=str(result.message),
        iterations=int(result.nit),
    )