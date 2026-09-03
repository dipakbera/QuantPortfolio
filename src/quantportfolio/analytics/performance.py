import math
from numbers import Real

import pandas as pd

def calculate_maximum_drawdown_duration(
    portfolio_value: pd.Series,
) -> int:
    """
    Calculate maximum drawdown duration in observations.

    Drawdown duration is the number of consecutive observations
    for which portfolio value remains below its previously
    achieved running maximum.

    A recovery to the previous maximum resets the duration.

    If the portfolio remains underwater at the end of the
    series, the unfinished drawdown is included.
    """

    _validate_numeric_series(
        portfolio_value,
        "Portfolio value",
    )

    if (
        portfolio_value.astype(float)
        <= 0.0
    ).any():
        raise ValueError(
            "Portfolio value must contain only positive values."
        )

    values = portfolio_value.astype(float)

    running_peak = values.cummax()

    underwater = (
        values < running_peak
    )

    current_duration = 0
    maximum_duration = 0

    for is_underwater in underwater:
        if is_underwater:
            current_duration += 1

            maximum_duration = max(
                maximum_duration,
                current_duration,
            )
        else:
            current_duration = 0

    return maximum_duration

def _validate_numeric_series(
    values: pd.Series,
    name: str,
) -> None:
    if not isinstance(values, pd.Series):
        raise ValueError(
            f"{name} must be a pandas Series."
        )

    if values.empty:
        raise ValueError(
            f"{name} cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(values):
        raise ValueError(
            f"{name} must be numeric."
        )

    if values.isna().any():
        raise ValueError(
            f"{name} cannot contain missing values."
        )

    if not values.map(math.isfinite).all():
        raise ValueError(
            f"{name} must contain only finite values."
        )


def calculate_total_return(
    returns: pd.Series,
) -> float:
    """
    Calculate the compounded total return.

    Total return is:

        product(1 + r_t) - 1
    """
    _validate_numeric_series(
        returns,
        "Returns",
    )

    if (returns <= -1.0).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    return float(
        (1.0 + returns).prod() - 1.0
    )

def calculate_annualized_return(
        returns: pd.Series,
        observations_per_year: Real = 252,
) -> float:
    """
    Calculate annualized compounded return from periodic returns.

    Annualized return is:

        (1 + total_return)
        ** (observations_per_year / number_of_observations)
        - 1

    observations_per_year defines the frequency of the supplied
    periodic return observations.

    Examples:

        daily returns   -> 252
        weekly returns  -> 52
        monthly returns -> 12
    """

    _validate_numeric_series(
        returns,
        "Returns",
    )

    if (returns <= -1.0).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    if (
            not isinstance(
                observations_per_year,
                Real,
            )
            or isinstance(
        observations_per_year,
        bool,
    )
            or not math.isfinite(
        observations_per_year
    )
            or observations_per_year <= 0.0
    ):
        raise ValueError(
            "Observations per year must be a "
            "positive finite numeric value."
        )

    total_return = calculate_total_return(
        returns
    )

    return float(
        (1.0 + total_return)
        ** (
                float(observations_per_year)
                / len(returns)
        )
        - 1.0
    )

def calculate_drawdown(
    portfolio_value: pd.Series,
) -> pd.Series:
    """
    Calculate percentage drawdown from the running portfolio peak.

    Drawdown is:

        portfolio_value / running_peak - 1
    """
    _validate_numeric_series(
        portfolio_value,
        "Portfolio value",
    )

    if (portfolio_value <= 0).any():
        raise ValueError(
            "Portfolio value must contain only positive values."
        )

    running_peak = portfolio_value.cummax()

    drawdown = (
        portfolio_value / running_peak - 1.0
    )

    drawdown.name = "drawdown"

    return drawdown


def calculate_maximum_drawdown(
    portfolio_value: pd.Series,
) -> float:
    """
    Calculate the maximum drawdown of a portfolio.

    Maximum drawdown is the most negative value in the
    drawdown series.
    """
    drawdown = calculate_drawdown(
        portfolio_value
    )

    return float(drawdown.min())