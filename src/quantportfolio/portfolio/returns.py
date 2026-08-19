import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights


def calculate_portfolio_return(
    portfolio_weights: PortfolioWeights,
    mean_returns: pd.Series,
) -> float:
    """
    Calculate the expected portfolio return.

    Portfolio return is the weighted sum of individual
    asset expected returns:

        E[Rp] = w^T μ
    """
    aligned_returns = mean_returns.reindex(
        portfolio_weights.weights.index
    )

    if aligned_returns.isna().any():
        raise ValueError(
            "Mean returns are missing for one or more portfolio assets."
        )

    return float(
        (
            portfolio_weights.weights
            * aligned_returns
        ).sum()
    )