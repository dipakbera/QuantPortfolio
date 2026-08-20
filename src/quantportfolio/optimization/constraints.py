import pandas as pd
from quantportfolio.optimization.models import PortfolioConstraints


def validate_fully_invested(
    weights: pd.Series,
    tolerance: float = 1e-12,
) -> None:
    """
    Validate the fully-invested portfolio constraint.

    A fully-invested portfolio has weights that sum to 1.
    """
    if not pd.api.types.is_numeric_dtype(weights):
        raise ValueError(
            "Portfolio constraint weights must be numeric."
        )

    if not abs(weights.sum() - 1.0) < tolerance:
        raise ValueError(
            "Portfolio constraint weights must sum to 1."
        )

def validate_long_only(
    weights: pd.Series,
) -> None:
    """
    Validate the long-only portfolio constraint.

    A long-only portfolio cannot contain negative weights.
    """
    if not pd.api.types.is_numeric_dtype(weights):
        raise ValueError(
            "Long-only portfolio weights must be numeric."
        )

    if weights.isna().any():
        raise ValueError(
            "Long-only portfolio weights cannot contain missing values."
        )

    if (weights < 0).any():
        raise ValueError(
            "Long-only portfolio weights must be non-negative."
        )

def validate_upper_bounds(
    weights: pd.Series,
    upper_bounds: pd.Series,
    tolerance: float = 1e-12,
) -> None:
    """
    Validate individual portfolio upper-weight bounds.
    """
    if not weights.index.is_unique:
        raise ValueError(
            "Portfolio constraint weight symbols must be unique."
        )

    if not upper_bounds.index.is_unique:
        raise ValueError(
            "Portfolio upper-bound symbols must be unique."
        )

    if not pd.api.types.is_numeric_dtype(weights):
        raise ValueError(
            "Portfolio constraint weights must be numeric."
        )

    if not pd.api.types.is_numeric_dtype(upper_bounds):
        raise ValueError(
            "Portfolio upper bounds must be numeric."
        )

    if weights.isna().any():
        raise ValueError(
            "Portfolio constraint weights cannot contain missing values."
        )

    if upper_bounds.isna().any():
        raise ValueError(
            "Portfolio upper bounds cannot contain missing values."
        )

    if (
        not weights.index.isin(upper_bounds.index).all()
        or not upper_bounds.index.isin(weights.index).all()
    ):
        raise ValueError(
            "Portfolio weight and upper-bound symbols must match."
        )

    aligned_upper_bounds = upper_bounds.reindex(weights.index)

    if (aligned_upper_bounds < 0).any():
        raise ValueError(
            "Portfolio upper bounds must be non-negative."
        )

    if upper_bounds.sum() < 1.0 - tolerance:
        raise ValueError(
            "Portfolio upper bounds cannot support a fully invested portfolio."
        )

    if (weights > aligned_upper_bounds + tolerance).any():
        raise ValueError(
            "Portfolio weights cannot exceed their upper bounds."
        )

def validate_lower_bounds(
    weights: pd.Series,
    lower_bounds: pd.Series,
    tolerance: float = 1e-12,
) -> None:
    """
    Validate individual portfolio lower-weight bounds.
    """
    if not weights.index.is_unique:
        raise ValueError(
            "Portfolio constraint weight symbols must be unique."
        )

    if not lower_bounds.index.is_unique:
        raise ValueError(
            "Portfolio lower-bound symbols must be unique."
        )

    if not pd.api.types.is_numeric_dtype(weights):
        raise ValueError(
            "Portfolio constraint weights must be numeric."
        )

    if not pd.api.types.is_numeric_dtype(lower_bounds):
        raise ValueError(
            "Portfolio lower bounds must be numeric."
        )

    if weights.isna().any():
        raise ValueError(
            "Portfolio constraint weights cannot contain missing values."
        )

    if lower_bounds.isna().any():
        raise ValueError(
            "Portfolio lower bounds cannot contain missing values."
        )

    if (
        not weights.index.isin(lower_bounds.index).all()
        or not lower_bounds.index.isin(weights.index).all()
    ):
        raise ValueError(
            "Portfolio weight and lower-bound symbols must match."
        )

    aligned_lower_bounds = lower_bounds.reindex(weights.index)

    if (aligned_lower_bounds < 0).any():
        raise ValueError(
            "Portfolio lower bounds must be non-negative."
        )

    if lower_bounds.sum() > 1.0 + tolerance:
        raise ValueError(
            "Portfolio lower bounds cannot support a fully invested portfolio."
        )

    if (weights < aligned_lower_bounds - tolerance).any():
        raise ValueError(
            "Portfolio weights cannot fall below their lower bounds."
        )

def _validate_compatible_bounds(
    lower_bounds: pd.Series,
    upper_bounds: pd.Series,
    tolerance: float,
) -> None:
    """
    Validate that lower and upper bounds form a consistent mandate.
    """
    if not lower_bounds.index.is_unique:
        raise ValueError(
            "Portfolio lower-bound symbols must be unique."
        )

    if not upper_bounds.index.is_unique:
        raise ValueError(
            "Portfolio upper-bound symbols must be unique."
        )

    if not pd.api.types.is_numeric_dtype(lower_bounds):
        raise ValueError(
            "Portfolio lower bounds must be numeric."
        )

    if not pd.api.types.is_numeric_dtype(upper_bounds):
        raise ValueError(
            "Portfolio upper bounds must be numeric."
        )

    if lower_bounds.isna().any():
        raise ValueError(
            "Portfolio lower bounds cannot contain missing values."
        )

    if upper_bounds.isna().any():
        raise ValueError(
            "Portfolio upper bounds cannot contain missing values."
        )

    if (
        not lower_bounds.index.isin(upper_bounds.index).all()
        or not upper_bounds.index.isin(lower_bounds.index).all()
    ):
        raise ValueError(
            "Portfolio lower-bound and upper-bound symbols must match."
        )

    aligned_upper_bounds = upper_bounds.reindex(lower_bounds.index)

    if (lower_bounds > aligned_upper_bounds + tolerance).any():
        raise ValueError(
            "Portfolio lower bounds cannot exceed upper bounds."
        )


def validate_portfolio_constraints(
    weights: pd.Series,
    constraints: PortfolioConstraints,
    tolerance: float = 1e-12,
) -> None:
    """
    Validate a candidate portfolio against its investment mandate.
    """
    validate_fully_invested(weights, tolerance=tolerance)
    validate_long_only(weights)

    if (
        constraints.lower_bounds is not None
        and constraints.upper_bounds is not None
    ):
        _validate_compatible_bounds(
            constraints.lower_bounds,
            constraints.upper_bounds,
            tolerance,
        )

    if constraints.lower_bounds is not None:
        validate_lower_bounds(
            weights,
            constraints.lower_bounds,
            tolerance=tolerance,
        )

    if constraints.upper_bounds is not None:
        validate_upper_bounds(
            weights,
            constraints.upper_bounds,
            tolerance=tolerance,
        )