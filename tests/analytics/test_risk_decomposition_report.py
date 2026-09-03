import pandas as pd
import pytest

from quantportfolio.analytics.models import (
    RiskDecompositionReport,
)
from quantportfolio.analytics.risk_report import (
    calculate_risk_decomposition_report,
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


def test_risk_report_returns_structured_result():
    result = calculate_risk_decomposition_report(
        _build_weights(),
        _build_covariance(),
    )

    assert isinstance(
        result,
        RiskDecompositionReport,
    )


def test_risk_report_contains_expected_columns():
    result = calculate_risk_decomposition_report(
        _build_weights(),
        _build_covariance(),
    )

    assert list(result.table.columns) == [
        "weight",
        "marginal_risk_contribution",
        "component_risk_contribution",
        "percentage_risk_contribution",
    ]


def test_risk_report_preserves_symbol_order():
    result = calculate_risk_decomposition_report(
        _build_weights(),
        _build_covariance(),
    )

    assert list(result.table.index) == [
        "AAPL",
        "MSFT",
    ]

    assert result.table.index.name == "symbol"


def test_risk_report_preserves_portfolio_weights():
    result = calculate_risk_decomposition_report(
        _build_weights(),
        _build_covariance(),
    )

    assert result.table.loc[
        "AAPL",
        "weight",
    ] == pytest.approx(0.60)

    assert result.table.loc[
        "MSFT",
        "weight",
    ] == pytest.approx(0.40)


def test_component_risk_contributions_sum_to_portfolio_volatility():
    result = calculate_risk_decomposition_report(
        _build_weights(),
        _build_covariance(),
    )

    assert (
        result.table[
            "component_risk_contribution"
        ].sum()
        == pytest.approx(
            result.portfolio_volatility
        )
    )


def test_percentage_risk_contributions_sum_to_one():
    result = calculate_risk_decomposition_report(
        _build_weights(),
        _build_covariance(),
    )

    assert (
        result.table[
            "percentage_risk_contribution"
        ].sum()
        == pytest.approx(1.0)
    )


def test_risk_report_aligns_reordered_covariance():
    covariance = _build_covariance().reindex(
        index=[
            "MSFT",
            "AAPL",
        ],
        columns=[
            "MSFT",
            "AAPL",
        ],
    )

    result = calculate_risk_decomposition_report(
        _build_weights(),
        covariance,
    )

    assert list(result.table.index) == [
        "AAPL",
        "MSFT",
    ]