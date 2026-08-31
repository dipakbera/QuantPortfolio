import math

import pandas as pd

from quantportfolio.portfolio.models import (
    PortfolioWeights,
)
from quantportfolio.portfolio.validation import (
    validate_portfolio_weights,
)
from quantportfolio.analytics.models import (
    RiskDecomposition,
)

def calculate_risk_decomposition(
    portfolio_weights: PortfolioWeights,
    covariance: pd.DataFrame,
) -> RiskDecomposition:
    """
    Calculate a complete structured portfolio risk decomposition.

    The result contains:
    - total portfolio volatility,
    - marginal risk contributions,
    - component risk contributions,
    - percentage risk contributions.
    """

    weights, aligned_covariance = (
        _prepare_risk_inputs(
            portfolio_weights,
            covariance,
        )
    )

    portfolio_volatility = (
        _calculate_portfolio_volatility(
            weights,
            aligned_covariance,
        )
    )

    marginal_contributions = (
        calculate_marginal_risk_contribution(
            portfolio_weights,
            covariance,
        )
    )

    component_contributions = (
        calculate_component_risk_contribution(
            portfolio_weights,
            covariance,
        )
    )

    percentage_contributions = (
        calculate_percentage_risk_contribution(
            portfolio_weights,
            covariance,
        )
    )

    return RiskDecomposition(
        portfolio_volatility=portfolio_volatility,
        marginal_contributions=(
            marginal_contributions
        ),
        component_contributions=(
            component_contributions
        ),
        percentage_contributions=(
            percentage_contributions
        ),
    )

def _prepare_risk_inputs(
    portfolio_weights: PortfolioWeights,
    covariance: pd.DataFrame,
) -> tuple[pd.Series, pd.DataFrame]:
    """
    Validate and align portfolio weights and covariance matrix.
    """

    validate_portfolio_weights(
        portfolio_weights
    )

    if not isinstance(
        covariance,
        pd.DataFrame,
    ):
        raise ValueError(
            "Covariance must be a pandas DataFrame."
        )

    if covariance.empty:
        raise ValueError(
            "Covariance cannot be empty."
        )

    if covariance.index.has_duplicates:
        raise ValueError(
            "Covariance index symbols must be unique."
        )

    if covariance.columns.has_duplicates:
        raise ValueError(
            "Covariance column symbols must be unique."
        )

    if covariance.isna().any().any():
        raise ValueError(
            "Covariance cannot contain missing values."
        )

    if not all(
        pd.api.types.is_numeric_dtype(
            covariance[column]
        )
        for column in covariance.columns
    ):
        raise ValueError(
            "Covariance values must be numeric."
        )

    if not covariance.map(
        math.isfinite
    ).all().all():
        raise ValueError(
            "Covariance values must be finite."
        )

    weight_symbols = set(
        portfolio_weights.weights.index
    )

    row_symbols = set(
        covariance.index
    )

    column_symbols = set(
        covariance.columns
    )

    if (
        weight_symbols != row_symbols
        or weight_symbols != column_symbols
    ):
        raise ValueError(
            "Covariance symbols must exactly match "
            "portfolio weight symbols."
        )

    symbol_order = (
        portfolio_weights.weights.index
    )

    aligned_covariance = covariance.reindex(
        index=symbol_order,
        columns=symbol_order,
    ).astype(float)

    tolerance = 1e-12

    difference = (
        aligned_covariance
        - aligned_covariance.T
    ).abs()

    if (
        difference.to_numpy().max()
        > tolerance
    ):
        raise ValueError(
            "Covariance matrix must be symmetric."
        )

    return (
        portfolio_weights.weights.astype(float),
        aligned_covariance,
    )


def _calculate_portfolio_volatility(
    weights: pd.Series,
    covariance: pd.DataFrame,
) -> float:
    """
    Calculate portfolio volatility from aligned inputs.
    """

    portfolio_variance = float(
        weights.to_numpy()
        @ covariance.to_numpy()
        @ weights.to_numpy()
    )

    if (
        not math.isfinite(
            portfolio_variance
        )
        or portfolio_variance <= 0.0
    ):
        raise ValueError(
            "Portfolio volatility must be positive."
        )

    return float(
        math.sqrt(
            portfolio_variance
        )
    )


def calculate_marginal_risk_contribution(
    portfolio_weights: PortfolioWeights,
    covariance: pd.DataFrame,
) -> pd.Series:
    """
    Calculate marginal contribution to portfolio volatility.

    MCR = Sigma @ w / portfolio_volatility
    """

    weights, aligned_covariance = (
        _prepare_risk_inputs(
            portfolio_weights,
            covariance,
        )
    )

    portfolio_volatility = (
        _calculate_portfolio_volatility(
            weights,
            aligned_covariance,
        )
    )

    marginal = (
        aligned_covariance
        @ weights
    ) / portfolio_volatility

    marginal.name = (
        "marginal_risk_contribution"
    )

    return marginal.astype(float)


def calculate_component_risk_contribution(
    portfolio_weights: PortfolioWeights,
    covariance: pd.DataFrame,
) -> pd.Series:
    """
    Calculate each asset's contribution to portfolio volatility.

    Component contribution:

        CR_i = w_i * MCR_i

    Component contributions sum to portfolio volatility.
    """

    weights, aligned_covariance = (
        _prepare_risk_inputs(
            portfolio_weights,
            covariance,
        )
    )

    portfolio_volatility = (
        _calculate_portfolio_volatility(
            weights,
            aligned_covariance,
        )
    )

    marginal = (
        aligned_covariance
        @ weights
    ) / portfolio_volatility

    component = (
        weights
        * marginal
    )

    component.name = (
        "component_risk_contribution"
    )

    return component.astype(float)


def calculate_percentage_risk_contribution(
    portfolio_weights: PortfolioWeights,
    covariance: pd.DataFrame,
) -> pd.Series:
    """
    Calculate percentage contribution to portfolio volatility.

    Percentage contributions sum to one.

    Negative contributions are possible when an asset provides
    diversification or hedging benefits.
    """

    weights, aligned_covariance = (
        _prepare_risk_inputs(
            portfolio_weights,
            covariance,
        )
    )

    portfolio_volatility = (
        _calculate_portfolio_volatility(
            weights,
            aligned_covariance,
        )
    )

    marginal = (
        aligned_covariance
        @ weights
    ) / portfolio_volatility

    component = (
        weights
        * marginal
    )

    percentage = (
        component
        / portfolio_volatility
    )

    percentage.name = (
        "percentage_risk_contribution"
    )

    return percentage.astype(float)