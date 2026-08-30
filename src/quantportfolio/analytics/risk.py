import math
from numbers import Real

import pandas as pd

def calculate_downside_deviation(
    returns: pd.Series,
    minimum_acceptable_return: float = 0.0,
    observations_per_year: float = 252,
) -> float:
    """
    Calculate annualized downside deviation.

    minimum_acceptable_return is expressed as an annual rate.

    The annual target is converted to its equivalent periodic
    rate before downside deviations are calculated.

    Only observations below the periodic target contribute to
    downside deviation.
    """

    if not isinstance(
        returns,
        pd.Series,
    ):
        raise ValueError(
            "Returns must be a pandas Series."
        )

    if returns.empty:
        raise ValueError(
            "Returns cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        returns
    ):
        raise ValueError(
            "Returns must be numeric."
        )

    if returns.isna().any():
        raise ValueError(
            "Returns cannot contain missing values."
        )

    if not returns.map(
        math.isfinite
    ).all():
        raise ValueError(
            "Returns must contain only finite values."
        )

    if (
        not isinstance(
            minimum_acceptable_return,
            Real,
        )
        or isinstance(
            minimum_acceptable_return,
            bool,
        )
        or not math.isfinite(
            minimum_acceptable_return
        )
    ):
        raise ValueError(
            "Minimum acceptable return must be "
            "a finite numeric value."
        )

    if minimum_acceptable_return <= -1.0:
        raise ValueError(
            "Minimum acceptable return must be "
            "greater than -1."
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
            "Observations per year must be "
            "a positive finite numeric value."
        )

    periodic_target = (
        (
            1.0
            + float(
                minimum_acceptable_return
            )
        )
        ** (
            1.0
            / float(
                observations_per_year
            )
        )
        - 1.0
    )

    deviations = (
        returns.astype(float)
        - periodic_target
    )

    downside = deviations.clip(
        upper=0.0
    )

    periodic_downside_deviation = (
        float(
            (
                downside.pow(2)
            ).mean()
        )
        ** 0.5
    )

    return float(
        periodic_downside_deviation
        * math.sqrt(
            float(
                observations_per_year
            )
        )
    )


def calculate_sortino_ratio(
    returns: pd.Series,
    minimum_acceptable_return: float = 0.0,
    observations_per_year: float = 252,
) -> float:
    """
    Calculate the annualized Sortino ratio.

    minimum_acceptable_return is expressed as an annual rate.

    Sortino ratio:

        (
            annualized portfolio return
            - annual minimum acceptable return
        )
        / annualized downside deviation
    """

    downside_deviation = (
        calculate_downside_deviation(
            returns,
            minimum_acceptable_return=(
                minimum_acceptable_return
            ),
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    if downside_deviation == 0.0:
        raise ValueError(
            "Downside deviation cannot be zero."
        )

    annualized_return = float(
        (
            1.0
            + returns.astype(float)
        ).prod()
        ** (
            float(
                observations_per_year
            )
            / len(returns)
        )
        - 1.0
    )

    return float(
        (
            annualized_return
            - float(
                minimum_acceptable_return
            )
        )
        / downside_deviation
    )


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