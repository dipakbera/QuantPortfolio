import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights

import math

# import pandas as pd

# from quantportfolio.portfolio.models import PortfolioWeights


def calculate_portfolio_variance(
    portfolio_weights: PortfolioWeights,
    covariance_matrix: pd.DataFrame,
) -> float:
    """
    Calculate portfolio variance.

    Portfolio variance is:

        σp² = wᵀΣw

    The covariance matrix must contain all assets
    represented in the portfolio weights.
    """
    symbols = portfolio_weights.weights.index

    aligned_covariance = covariance_matrix.reindex(
        index=symbols,
        columns=symbols,
    )

    if aligned_covariance.isna().any().any():
        raise ValueError(
            "Covariance matrix is missing one or more portfolio assets."
        )

    weights = portfolio_weights.weights.to_numpy()

    covariance = aligned_covariance.to_numpy()

    variance = weights.T @ covariance @ weights

    return float(variance)

def calculate_portfolio_volatility(
    portfolio_weights: PortfolioWeights,
    covariance_matrix: pd.DataFrame,
) -> float:
    """
    Calculate portfolio volatility.

    Portfolio volatility is the square root of
    portfolio variance.
    """
    variance = calculate_portfolio_variance(
        portfolio_weights,
        covariance_matrix,
    )

    if variance < 0:
        raise ValueError(
            "Portfolio variance cannot be negative."
        )

    return math.sqrt(variance)