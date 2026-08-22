import math
from numbers import Real

import pandas as pd


def calculate_portfolio_value(
    portfolio_returns: pd.Series,
    initial_capital: float,
) -> pd.Series:
    """
    Calculate the compounded portfolio value from portfolio returns.

    The first return observation is applied to the initial capital.

    For each observation:

        V_t = V_(t-1) * (1 + r_t)

    Missing and non-finite return observations are rejected rather
    than silently repaired.
    """
    if (
        not isinstance(initial_capital, Real)
        or isinstance(initial_capital, bool)
        or not math.isfinite(initial_capital)
        or initial_capital <= 0
    ):
        raise ValueError(
            "Initial capital must be a positive finite numeric value."
        )

    if not isinstance(portfolio_returns, pd.Series):
        raise ValueError(
            "Portfolio returns must be a pandas Series."
        )

    if portfolio_returns.empty:
        raise ValueError(
            "Portfolio returns cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        portfolio_returns
    ):
        raise ValueError(
            "Portfolio returns must be numeric."
        )

    if portfolio_returns.isna().any():
        raise ValueError(
            "Portfolio returns cannot contain missing values."
        )

    if not portfolio_returns.map(math.isfinite).all():
        raise ValueError(
            "Portfolio returns must contain only finite values."
        )

    portfolio_value = (
        initial_capital
        * (1.0 + portfolio_returns).cumprod()
    )

    portfolio_value.name = "portfolio_value"

    return portfolio_value