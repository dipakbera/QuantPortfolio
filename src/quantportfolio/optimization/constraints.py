import pandas as pd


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