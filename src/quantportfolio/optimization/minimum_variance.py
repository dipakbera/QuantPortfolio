import numpy as np
import pandas as pd
from scipy.optimize import minimize

from quantportfolio.optimization._utilities import (
    build_feasible_initial_weights,
    validate_covariance_matrix,
)
from quantportfolio.optimization.constraints import (
    validate_portfolio_constraints,
)
from quantportfolio.optimization.models import (
    OptimizationResult,
    PortfolioConstraints,
)
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)
from quantportfolio.portfolio.models import PortfolioWeights


def optimize_minimum_variance(
    covariance_matrix: pd.DataFrame,
    constraints: PortfolioConstraints,
    tolerance: float = 1e-12,
) -> OptimizationResult:
    """
    Find the fully-invested, long-only portfolio with minimum variance.
    """
    aligned_covariance = validate_covariance_matrix(
        covariance_matrix,
        tolerance=tolerance,
    )
    symbols = aligned_covariance.index
    covariance = aligned_covariance.to_numpy(dtype=float)

    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        constraints,
        tolerance=tolerance,
    )
    initial_weights = build_feasible_initial_weights(
        scipy_constraints,
        tolerance=tolerance,
    )

    result = minimize(
        fun=lambda weights: float(weights @ covariance @ weights),
        x0=initial_weights,
        jac=lambda weights: 2.0 * covariance @ weights,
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
            "Minimum-variance optimization failed: "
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
        objective_value=float(result.fun),
        success=bool(result.success),
        status=int(result.status),
        message=str(result.message),
        iterations=int(result.nit),
    )