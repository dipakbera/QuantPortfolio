import numpy as np
import pandas as pd

from quantportfolio.optimization.scipy import (
    ScipyPortfolioConstraints,
)


def validate_covariance_matrix(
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


def build_feasible_initial_weights(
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