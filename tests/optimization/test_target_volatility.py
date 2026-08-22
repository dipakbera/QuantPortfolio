import pandas as pd
import pytest

from quantportfolio.optimization.models import PortfolioConstraints
from quantportfolio.optimization.target_volatility import (
    optimize_target_volatility,
)


def test_target_volatility_maximizes_return_at_requested_volatility():
    mean_returns = pd.Series(
        [0.05, 0.15],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.00],
            [0.00, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    optimization_result = optimize_target_volatility(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        target_volatility=0.20,
    )

    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(
        0.3846153846,
        abs=1e-7,
    )
    assert portfolio_weights.weights["MSFT"] == pytest.approx(
        0.6153846154,
        abs=1e-7,
    )
    assert optimization_result.objective_value == pytest.approx(
        0.1115384615,
        abs=1e-7,
    )


def test_target_volatility_respects_upper_bounds():
    mean_returns = pd.Series(
        [0.05, 0.15],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.00],
            [0.00, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )
    constraints = PortfolioConstraints(
        upper_bounds=pd.Series(
            [1.00, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        ),
    )

    optimization_result = optimize_target_volatility(
        mean_returns,
        covariance_matrix,
        constraints,
        target_volatility=0.20,
    )

    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(
        1.00,
        abs=1e-7,
    )
    assert portfolio_weights.weights["MSFT"] == pytest.approx(
        0.00,
        abs=1e-7,
    )


def test_target_volatility_rejects_infeasible_target():
    mean_returns = pd.Series(
        [0.05, 0.15],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.00],
            [0.00, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="is infeasible"):
        optimize_target_volatility(
            mean_returns,
            covariance_matrix,
            PortfolioConstraints(),
            target_volatility=0.10,
        )


def test_target_volatility_aligns_mean_returns_by_symbol():
    mean_returns = pd.Series(
        [0.15, 0.05],
        index=["MSFT", "AAPL"],
        dtype=float,
    )
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.00],
            [0.00, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    optimization_result = optimize_target_volatility(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        target_volatility=0.20,
    )

    assert optimization_result.portfolio_weights.weights[
        "MSFT"
    ] == pytest.approx(0.6153846154, abs=1e-7)