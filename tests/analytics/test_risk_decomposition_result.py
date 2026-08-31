import pandas as pd
import pytest

from quantportfolio.analytics.models import (
    RiskDecomposition,
)
from quantportfolio.analytics.risk_decomposition import (
    calculate_risk_decomposition,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)


def _build_weights() -> PortfolioWeights:
    return PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=[
                "AAPL",
                "MSFT",
            ],
            dtype=float,
        )
    )


def _build_covariance() -> pd.DataFrame:
    return pd.DataFrame(
        [
            [0.0400, 0.0060],
            [0.0060, 0.0225],
        ],
        index=[
            "AAPL",
            "MSFT",
        ],
        columns=[
            "AAPL",
            "MSFT",
        ],
        dtype=float,
    )


def test_risk_decomposition_returns_structured_result():
    result = calculate_risk_decomposition(
        _build_weights(),
        _build_covariance(),
    )

    assert isinstance(
        result,
        RiskDecomposition,
    )


def test_risk_decomposition_component_contributions_sum_to_volatility():
    result = calculate_risk_decomposition(
        _build_weights(),
        _build_covariance(),
    )

    assert (
        result.component_contributions.sum()
        == pytest.approx(
            result.portfolio_volatility
        )
    )


def test_risk_decomposition_percentage_contributions_sum_to_one():
    result = calculate_risk_decomposition(
        _build_weights(),
        _build_covariance(),
    )

    assert (
        result.percentage_contributions.sum()
        == pytest.approx(1.0)
    )


def test_risk_decomposition_preserves_symbol_order():
    result = calculate_risk_decomposition(
        _build_weights(),
        _build_covariance(),
    )

    expected_symbols = [
        "AAPL",
        "MSFT",
    ]

    assert list(
        result.marginal_contributions.index
    ) == expected_symbols

    assert list(
        result.component_contributions.index
    ) == expected_symbols

    assert list(
        result.percentage_contributions.index
    ) == expected_symbols