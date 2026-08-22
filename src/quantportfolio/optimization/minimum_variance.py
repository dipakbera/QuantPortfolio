import numpy as np
import pandas as pd
from scipy.optimize import minimize

from quantportfolio.optimization.constraints import (
    validate_portfolio_constraints,
)
from quantportfolio.optimization.models import (
    OptimizationResult,
    PortfolioConstraints,
)
from quantportfolio.optimization.scipy import (
    ScipyPortfolioConstraints,
    build_scipy_portfolio_constraints,
)
from quantportfolio.portfolio.models import PortfolioWeights


def _validate_covariance_matrix(
    covariance_matrix: pd.DataFrame,
    tolerance: float = 1e-12,
) -> pd.DataFrame:
    """
    Validate and symbol-align a covariance matrix for optimization.
    """
    if covariance_matrix.empty:
        raise ValueError(
            "Covariance matrix cannot be empty."
        )

    if not covariance_matrix.index.is_unique:
        raise ValueError(
            "Covariance matrix row symbols must be unique."
        )

    if not covariance_matrix.columns.is_unique:
        raise ValueError(
            "Covariance matrix column symbols must be unique."
        )

    if (
        not covariance_matrix.index.isin(covariance_matrix.columns).all()
        or not covariance_matrix.columns.isin(covariance_matrix.index).all()
    ):
        raise ValueError(
            "Covariance matrix row and column symbols must match."
        )

    if not all(
        pd.api.types.is_numeric_dtype(dtype)
        for dtype in covariance_matrix.dtypes
    ):
        raise ValueError(
            "Covariance matrix values must be numeric."
        )

    aligned_covariance = covariance_matrix.reindex(
        index=covariance_matrix.index,
        columns=covariance_matrix.index,
    )

    if aligned_covariance.isna().any().any():
        raise ValueError(
            "Covariance matrix cannot contain missing values."
        )

    covariance = aligned_covariance.to_numpy(dtype=float)

    if not np.isfinite(covariance).all():
        raise ValueError(
            "Covariance matrix values must be finite."
        )

    if not np.allclose(
        covariance,
        covariance.T,
        rtol=0.0,
        atol=tolerance,
    ):
        raise ValueError(
            "Covariance matrix must be symmetric."
        )

    return aligned_covariance


def _build_feasible_initial_weights(
    scipy_constraints: ScipyPortfolioConstraints,
    tolerance: float = 1e-12,
) -> np.ndarray:
    """
    Construct a deterministic fully-invested point within the bounds.
    """
    weights = scipy_constraints.bounds.lb.astype(float).copy()
    remaining_weight = 1.0 - weights.sum()

    for index, upper_bound in enumerate(scipy_constraints.bounds.ub):
        available_capacity = upper_bound - weights[index]
        allocation = min(remaining_weight, available_capacity)

        if allocation > 0:
            weights[index] += allocation
            remaining_weight -= allocation

        if remaining_weight <= tolerance:
            break

    if remaining_weight > tolerance:
        raise ValueError(
            "Portfolio bounds cannot support a fully invested portfolio."
        )

    return weights


def optimize_minimum_variance(
    covariance_matrix: pd.DataFrame,
    constraints: PortfolioConstraints,
    tolerance: float = 1e-12,
) -> OptimizationResult:
    """
    Find the fully-invested, long-only portfolio with minimum variance.
    """
    aligned_covariance = _validate_covariance_matrix(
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
    initial_weights = _build_feasible_initial_weights(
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

    # return portfolio_weights
    return OptimizationResult(
        portfolio_weights=portfolio_weights,
        objective_value=float(result.fun),
        success=bool(result.success),
        status=int(result.status),
        message=str(result.message),
        iterations=int(result.nit),
    )