import math
from numbers import Real

import pandas as pd

from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
)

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

def calculate_calmar_ratio(
    returns: pd.Series,
) -> float:
    """
    Calculate the Calmar ratio.

    Calmar ratio:

        annualized return
        -----------------
        absolute maximum drawdown

    Maximum drawdown is calculated from the normalized wealth
    path implied by the supplied periodic returns.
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
        returns.astype(float)
        <= -1.0
    ).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    wealth = (
        1.0
        + returns.astype(float)
    ).cumprod()

    wealth.name = "portfolio_value"

    annualized_return = (
        calculate_annualized_return(
            returns.astype(float)
        )
    )

    maximum_drawdown = (
        calculate_maximum_drawdown(
            wealth
        )
    )

    if maximum_drawdown == 0.0:
        raise ValueError(
            "Maximum drawdown cannot be zero."
        )

    return float(
        annualized_return
        / abs(maximum_drawdown)
    )

def calculate_historical_var(
    returns: pd.Series,
    confidence_level: float = 0.95,
) -> float:
    """
    Calculate historical Value at Risk.

    VaR is reported as a positive loss magnitude.

    For example, with confidence_level=0.95, the 5th
    percentile of observed returns is used.

    If that lower-tail quantile is positive, VaR is zero.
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
            confidence_level,
            Real,
        )
        or isinstance(
            confidence_level,
            bool,
        )
        or not math.isfinite(
            confidence_level
        )
        or confidence_level <= 0.0
        or confidence_level >= 1.0
    ):
        raise ValueError(
            "Confidence level must be a finite numeric "
            "value strictly between 0 and 1."
        )

    tail_probability = (
        1.0
        - float(confidence_level)
    )

    tail_quantile = float(
        returns
        .astype(float)
        .quantile(
            tail_probability
        )
    )

    return float(
        max(
            0.0,
            -tail_quantile,
        )
    )

def calculate_historical_cvar(
    returns: pd.Series,
    confidence_level: float = 0.95,
) -> float:
    """
    Calculate historical Conditional Value at Risk
    (Expected Shortfall).

    CVaR is reported as a positive loss magnitude.

    The historical lower-tail quantile determines the
    loss threshold. All observations at or below that
    threshold are included in the tail average.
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
            confidence_level,
            Real,
        )
        or isinstance(
            confidence_level,
            bool,
        )
        or not math.isfinite(
            confidence_level
        )
        or confidence_level <= 0.0
        or confidence_level >= 1.0
    ):
        raise ValueError(
            "Confidence level must be a finite numeric "
            "value strictly between 0 and 1."
        )

    tail_probability = (
        1.0
        - float(confidence_level)
    )

    threshold = float(
        returns
        .astype(float)
        .quantile(
            tail_probability
        )
    )

    tail_returns = (
        returns
        .astype(float)
        .loc[
            returns.astype(float)
            <= threshold
        ]
    )

    if tail_returns.empty:
        raise ValueError(
            "Historical CVaR requires at least "
            "one tail observation."
        )

    average_tail_return = float(
        tail_returns.mean()
    )

    return float(
        max(
            0.0,
            -average_tail_return,
        )
    )