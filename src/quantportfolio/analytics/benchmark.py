import math
from numbers import Real

import pandas as pd


def _validate_return_series(
    returns: pd.Series,
    name: str,
) -> None:
    """
    Validate a return series used in benchmark analytics.
    """

    if not isinstance(
        returns,
        pd.Series,
    ):
        raise ValueError(
            f"{name} must be a pandas Series."
        )

    if returns.empty:
        raise ValueError(
            f"{name} cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        returns
    ):
        raise ValueError(
            f"{name} must be numeric."
        )

    if returns.isna().any():
        raise ValueError(
            f"{name} cannot contain missing values."
        )

    if not returns.map(
        math.isfinite
    ).all():
        raise ValueError(
            f"{name} must contain only finite values."
        )

    if not isinstance(
        returns.index,
        pd.DatetimeIndex,
    ):
        raise ValueError(
            f"{name} must have a DatetimeIndex."
        )

    if returns.index.has_duplicates:
        raise ValueError(
            f"{name} index cannot contain duplicates."
        )

    if not returns.index.is_monotonic_increasing:
        raise ValueError(
            f"{name} index must be sorted "
            "in ascending order."
        )


def _validate_observations_per_year(
    observations_per_year: Real,
) -> None:
    """
    Validate an annualization frequency.
    """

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
        or observations_per_year <= 0
    ):
        raise ValueError(
            "Observations per year must be a positive "
            "finite numeric value."
        )


def align_portfolio_and_benchmark_returns(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
) -> tuple[pd.Series, pd.Series]:
    """
    Align portfolio and benchmark returns to their common
    timestamps.

    Only timestamps present in both series are retained.
    """

    _validate_return_series(
        portfolio_returns,
        "Portfolio returns",
    )

    _validate_return_series(
        benchmark_returns,
        "Benchmark returns",
    )

    common_index = (
        portfolio_returns.index
        .intersection(
            benchmark_returns.index
        )
        .sort_values()
    )

    if common_index.empty:
        raise ValueError(
            "Portfolio and benchmark returns must contain "
            "overlapping timestamps."
        )

    aligned_portfolio = (
        portfolio_returns
        .reindex(common_index)
        .copy()
    )

    aligned_benchmark = (
        benchmark_returns
        .reindex(common_index)
        .copy()
    )

    return (
        aligned_portfolio,
        aligned_benchmark,
    )


def calculate_active_returns(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
) -> pd.Series:
    """
    Calculate periodic active returns.

    Active return is:

        portfolio return - benchmark return
    """

    (
        aligned_portfolio,
        aligned_benchmark,
    ) = align_portfolio_and_benchmark_returns(
        portfolio_returns,
        benchmark_returns,
    )

    active_returns = (
        aligned_portfolio
        - aligned_benchmark
    )

    active_returns.name = (
        "active_return"
    )

    return active_returns


def calculate_tracking_error(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    observations_per_year: Real = 252,
) -> float:
    """
    Calculate annualized tracking error.

    Tracking error is the sample standard deviation of periodic
    active returns annualized by:

        std(active returns, ddof=1)
        * sqrt(observations_per_year)
    """

    _validate_observations_per_year(
        observations_per_year
    )

    active_returns = (
        calculate_active_returns(
            portfolio_returns,
            benchmark_returns,
        )
    )

    if len(active_returns) < 2:
        raise ValueError(
            "Active returns must contain at least "
            "two observations."
        )

    return float(
        active_returns.std(ddof=1)
        * math.sqrt(
            observations_per_year
        )
    )


def calculate_information_ratio(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    observations_per_year: Real = 252,
) -> float:
    """
    Calculate the annualized information ratio.

    Periodic active return is:

        portfolio return - benchmark return

    Annualized active return is:

        mean(active returns)
        * observations_per_year

    Information ratio is:

        annualized active return
        / annualized tracking error
    """

    _validate_observations_per_year(
        observations_per_year
    )

    active_returns = (
        calculate_active_returns(
            portfolio_returns,
            benchmark_returns,
        )
    )

    if len(active_returns) < 2:
        raise ValueError(
            "Active returns must contain at least "
            "two observations."
        )

    tracking_error = (
        calculate_tracking_error(
            portfolio_returns,
            benchmark_returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    if math.isclose(
        tracking_error,
        0.0,
        rel_tol=0.0,
        abs_tol=1e-15,
    ):
        raise ValueError(
            "Information ratio cannot be calculated "
            "when tracking error is zero."
        )

    annualized_active_return = float(
        active_returns.mean()
        * observations_per_year
    )

    return float(
        annualized_active_return
        / tracking_error
    )


def calculate_beta(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
) -> float:
    """
    Calculate portfolio beta relative to a benchmark.

    Beta is:

        covariance(portfolio, benchmark)
        --------------------------------
              variance(benchmark)

    Returns are first aligned to common timestamps.
    """

    (
        aligned_portfolio,
        aligned_benchmark,
    ) = align_portfolio_and_benchmark_returns(
        portfolio_returns,
        benchmark_returns,
    )

    if len(aligned_portfolio) < 2:
        raise ValueError(
            "Beta requires at least two observations."
        )

    benchmark_variance = float(
        aligned_benchmark.var(
            ddof=1
        )
    )

    if math.isclose(
        benchmark_variance,
        0.0,
        rel_tol=0.0,
        abs_tol=1e-15,
    ):
        raise ValueError(
            "Beta cannot be calculated when "
            "benchmark variance is zero."
        )

    covariance = float(
        aligned_portfolio.cov(
            aligned_benchmark
        )
    )

    return float(
        covariance
        / benchmark_variance
    )


def calculate_alpha(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    risk_free_rate: Real = 0.0,
    observations_per_year: Real = 252,
) -> float:
    """
    Calculate annualized Jensen-style alpha.

    The supplied risk-free rate is interpreted as an annual
    rate and converted to an equivalent periodic rate.

    Periodic alpha is:

        mean(Rp - Rf)
        - beta * mean(Rb - Rf)

    Annualized alpha is:

        periodic_alpha * observations_per_year
    """

    if (
        not isinstance(
            risk_free_rate,
            Real,
        )
        or isinstance(
            risk_free_rate,
            bool,
        )
        or not math.isfinite(
            risk_free_rate
        )
    ):
        raise ValueError(
            "Risk-free rate must be a finite "
            "numeric value."
        )

    if risk_free_rate <= -1.0:
        raise ValueError(
            "Risk-free rate must be greater than -1."
        )

    _validate_observations_per_year(
        observations_per_year
    )

    (
        aligned_portfolio,
        aligned_benchmark,
    ) = align_portfolio_and_benchmark_returns(
        portfolio_returns,
        benchmark_returns,
    )

    if len(aligned_portfolio) < 2:
        raise ValueError(
            "Alpha requires at least two observations."
        )

    beta = calculate_beta(
        aligned_portfolio,
        aligned_benchmark,
    )

    periodic_risk_free_rate = float(
        (
            1.0 + risk_free_rate
        )
        ** (
            1.0
            / observations_per_year
        )
        - 1.0
    )

    portfolio_excess_returns = (
        aligned_portfolio
        - periodic_risk_free_rate
    )

    benchmark_excess_returns = (
        aligned_benchmark
        - periodic_risk_free_rate
    )

    periodic_alpha = float(
        portfolio_excess_returns.mean()
        - beta
        * benchmark_excess_returns.mean()
    )

    return float(
        periodic_alpha
        * observations_per_year
    )