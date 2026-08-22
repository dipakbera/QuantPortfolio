import pandas as pd
import pytest

from quantportfolio.optimization.minimum_variance import (
    optimize_minimum_variance,
)
from quantportfolio.optimization.models import PortfolioConstraints


def test_minimum_variance_optimizes_fully_invested_long_only_portfolio():
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    optimization_result = optimize_minimum_variance(
        covariance_matrix,
        PortfolioConstraints(),
    )
    portfolio_weights = optimization_result.portfolio_weights

    expected_weights = pd.Series(
        [0.08 / 0.11, 0.03 / 0.11],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    pd.testing.assert_series_equal(
        portfolio_weights.weights,
        expected_weights,
        check_exact=False,
        atol=1e-8,
    )
    assert optimization_result.success is True
    assert optimization_result.status == 0
    assert optimization_result.iterations > 0
    assert optimization_result.objective_value == pytest.approx(
        0.0035 / 0.11,
        abs=1e-8,
    )


def test_minimum_variance_respects_upper_bounds():
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )
    constraints = PortfolioConstraints(
        upper_bounds=pd.Series(
            [0.60, 1.00],
            index=["AAPL", "MSFT"],
            dtype=float,
        ),
    )

    optimization_result = optimize_minimum_variance(
        covariance_matrix,
        constraints,
    )
    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(0.60)
    assert portfolio_weights.weights["MSFT"] == pytest.approx(0.40)


def test_minimum_variance_preserves_covariance_symbol_order():
    covariance_matrix = pd.DataFrame(
        [
            [0.09, 0.01],
            [0.01, 0.04],
        ],
        index=["MSFT", "AAPL"],
        columns=["MSFT", "AAPL"],
        dtype=float,
    )

    optimization_result = optimize_minimum_variance(
        covariance_matrix,
        PortfolioConstraints(),
    )
    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights.index.tolist() == [
        "MSFT",
        "AAPL",
    ]
    assert portfolio_weights.weights["AAPL"] == pytest.approx(
        0.08 / 0.11,
        abs=1e-8,
    )


def test_minimum_variance_rejects_missing_covariance_values():
    covariance_matrix = pd.DataFrame(
        [
            [0.04, float("nan")],
            [float("nan"), 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="cannot contain missing values",
    ):
        optimize_minimum_variance(
            covariance_matrix,
            PortfolioConstraints(),
        )