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

    if not isinstance(
        portfolio_value,
        pd.Series,
    ):
        raise ValueError(
            "Portfolio value must be a pandas Series."
        )

    if portfolio_value.empty:
        raise ValueError(
            "Portfolio value cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        portfolio_value
    ):
        raise ValueError(
            "Portfolio value must be numeric."
        )

    if portfolio_value.isna().any():
        raise ValueError(
            "Portfolio value cannot contain missing values."
        )

    if not portfolio_value.map(
        math.isfinite
    ).all():
        raise ValueError(
            "Portfolio value must contain only finite values."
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
) -> float:
    """
    Calculate annualized compounded return.

    The annualization period is determined from the elapsed
    calendar time between the first and last observations.

    Annualized return is:

        (1 + total_return) ** (1 / years) - 1

    where:

        years = elapsed_days / 365
    """
    _validate_numeric_series(
        returns,
        "Returns",
    )

    if not isinstance(
        returns.index,
        pd.DatetimeIndex,
    ):
        raise ValueError(
            "Returns must have a DatetimeIndex."
        )

    if len(returns) < 2:
        raise ValueError(
            "Returns must contain at least two observations."
        )

    if not returns.index.is_monotonic_increasing:
        raise ValueError(
            "Returns index must be sorted in ascending order."
        )

    if returns.index.has_duplicates:
        raise ValueError(
            "Returns index cannot contain duplicates."
        )

    if (returns <= -1.0).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    elapsed_days = (
        returns.index[-1] - returns.index[0]
    ).total_seconds() / 86400.0

    years = elapsed_days / 365.0

    if years <= 0:
        raise ValueError(
            "Returns must span a positive time period."
        )

    total_return = calculate_total_return(
        returns
    )

    return float(
        (1.0 + total_return) ** (1.0 / years)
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