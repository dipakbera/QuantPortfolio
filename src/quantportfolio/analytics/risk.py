import math
from numbers import Real

import pandas as pd


def _validate_returns(
    returns: pd.Series,
) -> None:
    if not isinstance(returns, pd.Series):
        raise ValueError(
            "Returns must be a pandas Series."
        )

    if returns.empty:
        raise ValueError(
            "Returns cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(returns):
        raise ValueError(
            "Returns must be numeric."
        )

    if returns.isna().any():
        raise ValueError(
            "Returns cannot contain missing values."
        )

    if not returns.map(math.isfinite).all():
        raise ValueError(
            "Returns must contain only finite values."
        )


def calculate_annualized_volatility(
    returns: pd.Series,
    observations_per_year: Real = 252,
) -> float:
    """
    Calculate annualized volatility from periodic returns.

    Volatility is calculated using sample standard deviation:

        std(returns, ddof=1)

    and annualized as:

        std(returns) * sqrt(observations_per_year)

    The default of 252 observations per year corresponds to
    approximately the number of trading days in a year.
    """
    _validate_returns(returns)

    if (
        not isinstance(observations_per_year, Real)
        or isinstance(observations_per_year, bool)
        or not math.isfinite(observations_per_year)
        or observations_per_year <= 0
    ):
        raise ValueError(
            "Observations per year must be a positive "
            "finite numeric value."
        )

    if len(returns) < 2:
        raise ValueError(
            "Returns must contain at least two observations."
        )

    return float(
        returns.std(ddof=1)
        * math.sqrt(observations_per_year)
    )


def calculate_sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: Real = 0.0,
    observations_per_year: Real = 252,
) -> float:
    """
    Calculate the annualized Sharpe ratio.

    The risk-free rate is interpreted as an annual rate.

    The annualized excess return is calculated as:

        annualized_return - risk_free_rate

    Sharpe ratio is:

        annualized_excess_return / annualized_volatility
    """
    _validate_returns(returns)

    if (
        not isinstance(risk_free_rate, Real)
        or isinstance(risk_free_rate, bool)
        or not math.isfinite(risk_free_rate)
    ):
        raise ValueError(
            "Risk-free rate must be a finite numeric value."
        )

    if (
        not isinstance(observations_per_year, Real)
        or isinstance(observations_per_year, bool)
        or not math.isfinite(observations_per_year)
        or observations_per_year <= 0
    ):
        raise ValueError(
            "Observations per year must be a positive "
            "finite numeric value."
        )

    volatility = calculate_annualized_volatility(
        returns,
        observations_per_year,
    )

    if volatility == 0.0:
        raise ValueError(
            "Sharpe ratio cannot be calculated when "
            "volatility is zero."
        )

    annualized_return = (
        (1.0 + returns).prod()
        ** (
            observations_per_year
            / len(returns)
        )
        - 1.0
    )

    return float(
        (annualized_return - risk_free_rate)
        / volatility
    )