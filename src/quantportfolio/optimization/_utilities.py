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
    allocation_order: np.ndarray | None = None,
) -> np.ndarray:
    """
    Construct a deterministic fully-invested point within the bounds.
    """
    number_of_assets = len(scipy_constraints.symbols)

    if allocation_order is None:
        allocation_order = np.arange(number_of_assets)

    if set(allocation_order) != set(range(number_of_assets)):
        raise ValueError(
            "Allocation order must contain each asset exactly once."
        )

    weights = scipy_constraints.bounds.lb.astype(float).copy()
    remaining_weight = 1.0 - weights.sum()

    for index in allocation_order:
        upper_bound = scipy_constraints.bounds.ub[index]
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