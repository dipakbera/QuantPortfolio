import pandas as pd
import pytest

from quantportfolio.analytics.risk_decomposition import (
    calculate_component_risk_contribution,
    calculate_marginal_risk_contribution,
    calculate_percentage_risk_contribution,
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


def test_marginal_risk_contribution_preserves_symbols():
    result = calculate_marginal_risk_contribution(
        _build_weights(),
        _build_covariance(),
    )

    assert list(result.index) == [
        "AAPL",
        "MSFT",
    ]


def test_component_risk_contributions_sum_to_portfolio_volatility():
    weights = _build_weights()
    covariance = _build_covariance()

    result = calculate_component_risk_contribution(
        weights,
        covariance,
    )

    aligned_weights = (
        weights.weights.to_numpy()
    )

    aligned_covariance = (
        covariance.to_numpy()
    )

    portfolio_variance = float(
        aligned_weights
        @ aligned_covariance
        @ aligned_weights
    )

    expected_volatility = (
        portfolio_variance ** 0.5
    )

    assert result.sum() == pytest.approx(
        expected_volatility
    )


def test_percentage_risk_contributions_sum_to_one():
    result = calculate_percentage_risk_contribution(
        _build_weights(),
        _build_covariance(),
    )

    assert result.sum() == pytest.approx(
        1.0
    )


def test_component_risk_contribution_matches_weight_times_marginal():
    weights = _build_weights()

    marginal = (
        calculate_marginal_risk_contribution(
            weights,
            _build_covariance(),
        )
    )

    component = (
        calculate_component_risk_contribution(
            weights,
            _build_covariance(),
        )
    )

    expected = (
        weights.weights
        * marginal
    )

    pd.testing.assert_series_equal(
        component,
        expected.rename(
            "component_risk_contribution"
        ),
    )


def test_risk_decomposition_aligns_covariance_by_symbol():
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

    reordered = (
        calculate_component_risk_contribution(
            _build_weights(),
            covariance,
        )
    )

    canonical = (
        calculate_component_risk_contribution(
            _build_weights(),
            _build_covariance(),
        )
    )

    pd.testing.assert_series_equal(
        reordered,
        canonical,
    )


def test_risk_decomposition_rejects_missing_covariance_symbol():
    covariance = pd.DataFrame(
        [[0.04]],
        index=["AAPL"],
        columns=["AAPL"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="symbols",
    ):
        calculate_component_risk_contribution(
            _build_weights(),
            covariance,
        )


def test_risk_decomposition_rejects_extra_covariance_symbol():
    covariance = pd.DataFrame(
        [
            [0.04, 0.006, 0.001],
            [0.006, 0.0225, 0.001],
            [0.001, 0.001, 0.03],
        ],
        index=[
            "AAPL",
            "MSFT",
            "GOOG",
        ],
        columns=[
            "AAPL",
            "MSFT",
            "GOOG",
        ],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="symbols",
    ):
        calculate_component_risk_contribution(
            _build_weights(),
            covariance,
        )


def test_risk_decomposition_rejects_non_symmetric_covariance():
    covariance = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.02, 0.03],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="symmetric",
    ):
        calculate_component_risk_contribution(
            _build_weights(),
            covariance,
        )


def test_risk_decomposition_rejects_missing_covariance_values():
    covariance = _build_covariance()
    covariance.loc["AAPL", "MSFT"] = None

    with pytest.raises(
        ValueError,
        match="missing",
    ):
        calculate_component_risk_contribution(
            _build_weights(),
            covariance,
        )


def test_risk_decomposition_rejects_zero_portfolio_volatility():
    covariance = pd.DataFrame(
        [
            [0.0, 0.0],
            [0.0, 0.0],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="volatility",
    ):
        calculate_component_risk_contribution(
            _build_weights(),
            covariance,
        )