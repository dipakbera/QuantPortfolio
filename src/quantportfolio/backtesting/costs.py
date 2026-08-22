import math
from numbers import Real

# import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.portfolio.validation import (
    validate_portfolio_weights,
)


def calculate_turnover(
    previous_weights: PortfolioWeights,
    new_weights: PortfolioWeights,
) -> float:
    """
    Calculate one-way portfolio turnover between two portfolios.

    Turnover is:

        0.5 * sum(abs(new_weight - previous_weight))

    Portfolio symbols are aligned by symbol before calculation.
    Symbols appearing in only one portfolio are treated as having
    zero weight in the other portfolio.
    """
    validate_portfolio_weights(previous_weights)
    validate_portfolio_weights(new_weights)

    symbols = (
        previous_weights.weights.index
        .union(new_weights.weights.index)
    )

    previous_aligned = previous_weights.weights.reindex(
        symbols,
        fill_value=0.0,
    )

    new_aligned = new_weights.weights.reindex(
        symbols,
        fill_value=0.0,
    )

    return float(
        0.5
        * (new_aligned - previous_aligned)
        .abs()
        .sum()
    )


def calculate_transaction_cost(
    previous_weights: PortfolioWeights,
    new_weights: PortfolioWeights,
    transaction_cost_rate: float,
) -> float:
    """
    Calculate transaction cost as a fraction of portfolio value.

    Cost = turnover * transaction_cost_rate.
    """
    if (
        not isinstance(transaction_cost_rate, Real)
        or isinstance(transaction_cost_rate, bool)
        or not math.isfinite(transaction_cost_rate)
        or transaction_cost_rate < 0
    ):
        raise ValueError(
            "Transaction cost rate must be a non-negative "
            "finite numeric value."
        )

    turnover = calculate_turnover(
        previous_weights,
        new_weights,
    )

    return float(
        turnover * transaction_cost_rate
    )

def calculate_initial_turnover(
    new_weights: PortfolioWeights,
) -> float:
    """
    Calculate one-way turnover required to form an initial portfolio.

    With no existing portfolio, every target position must be
    established from zero.

    Turnover is:

        sum(abs(new_weight))
    """
    validate_portfolio_weights(new_weights)

    return float(
        new_weights.weights.abs().sum()
    )