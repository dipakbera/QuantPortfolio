import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights


def validate_portfolio_weights(
    portfolio_weights: PortfolioWeights,
) -> None:
    """
    Validate portfolio weights.

    Portfolio weights must:
    - have a unique symbol index
    - contain numeric values
    - contain no missing values
    - sum to 1
    """
    weights = portfolio_weights.weights

    if not weights.index.is_unique:
        raise ValueError(
            "Portfolio weights must have unique symbols."
        )

    if not pd.api.types.is_numeric_dtype(weights):
        raise ValueError(
            "Portfolio weights must be numeric."
        )

    if weights.isna().any():
        raise ValueError(
            "Portfolio weights cannot contain missing values."
        )

    if not abs(weights.sum() - 1.0) < 1e-12:
        raise ValueError(
            "Portfolio weights must sum to 1."
        )