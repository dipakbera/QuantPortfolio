import math
from numbers import Real

import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.portfolio.validation import (
    validate_portfolio_weights,
)
from quantportfolio.returns.models import ReturnData


def validate_estimation_data(
    estimation_data: ReturnData,
) -> None:
    """
    Validate canonical return data supplied to a strategy.
    """

    if not isinstance(
        estimation_data,
        ReturnData,
    ):
        raise ValueError(
            "Estimation data must be a ReturnData instance."
        )

    frame = estimation_data.frame

    required_columns = {
        "timestamp",
        "symbol",
        "return",
    }

    missing_columns = (
        required_columns - set(frame.columns)
    )

    if missing_columns:
        raise ValueError(
            "Estimation data is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    if frame.empty:
        raise ValueError(
            "Estimation data cannot be empty."
        )

    if frame["symbol"].isna().any():
        raise ValueError(
            "Estimation data contains missing symbols."
        )

    if frame["return"].isna().any():
        raise ValueError(
            "Estimation data contains missing returns."
        )

    if not pd.api.types.is_numeric_dtype(
        frame["return"]
    ):
        raise ValueError(
            "Returns must be numeric."
        )

    if not frame["return"].map(
        math.isfinite
    ).all():
        raise ValueError(
            "Returns must contain only finite values."
        )


def validate_strategy_config(
    config,
) -> None:
    """
    Validate optimization strategy configuration.
    """

    if not isinstance(
        config.min_weight,
        Real,
    ) or isinstance(
        config.min_weight,
        bool,
    ):
        raise ValueError(
            "Minimum weight must be numeric."
        )

    if not math.isfinite(
        config.min_weight
    ):
        raise ValueError(
            "Minimum weight must be finite."
        )

    if not isinstance(
        config.max_weight,
        Real,
    ) or isinstance(
        config.max_weight,
        bool,
    ):
        raise ValueError(
            "Maximum weight must be numeric."
        )

    if not math.isfinite(
        config.max_weight
    ):
        raise ValueError(
            "Maximum weight must be finite."
        )

    if config.min_weight < 0:
        raise ValueError(
            "Minimum weight cannot be negative."
        )

    if config.max_weight > 1:
        raise ValueError(
            "Maximum weight cannot exceed 1."
        )

    if config.min_weight > config.max_weight:
        raise ValueError(
            "Minimum weight cannot exceed maximum weight."
        )

    if not isinstance(
        config.risk_free_rate,
        Real,
    ) or isinstance(
        config.risk_free_rate,
        bool,
    ):
        raise ValueError(
            "Risk-free rate must be numeric."
        )

    if not math.isfinite(
        config.risk_free_rate
    ):
        raise ValueError(
            "Risk-free rate must be finite."
        )

    if not isinstance(
        config.observations_per_year,
        Real,
    ) or isinstance(
        config.observations_per_year,
        bool,
    ):
        raise ValueError(
            "Observations per year must be numeric."
        )

    if not math.isfinite(
        config.observations_per_year
    ):
        raise ValueError(
            "Observations per year must be finite."
        )

    if config.observations_per_year <= 0:
        raise ValueError(
            "Observations per year must be positive."
        )


def validate_strategy_output(
    portfolio_weights: PortfolioWeights,
) -> None:
    """
    Validate strategy-generated portfolio weights.
    """

    validate_portfolio_weights(
        portfolio_weights
    )

    weights = portfolio_weights.weights

    if not math.isclose(
        float(weights.sum()),
        1.0,
        rel_tol=1e-9,
        abs_tol=1e-9,
    ):
        raise ValueError(
            "Strategy weights must sum to 1."
        )