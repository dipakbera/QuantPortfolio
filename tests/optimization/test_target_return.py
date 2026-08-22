import pandas as pd
import pytest

from quantportfolio.optimization.models import PortfolioConstraints
from quantportfolio.optimization.target_return import (
    optimize_target_return,
)


def test_target_return_minimizes_variance_at_requested_return():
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

    optimization_result = optimize_target_return(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        target_return=0.10,
    )

    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(
        0.50,
        abs=1e-7,
    )
    assert portfolio_weights.weights["MSFT"] == pytest.approx(
        0.50,
        abs=1e-7,
    )
    assert (
        portfolio_weights.weights @ mean_returns
    ) == pytest.approx(0.10, abs=1e-7)


def test_target_return_respects_portfolio_bounds():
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
            [0.40, 1.00],
            index=["AAPL", "MSFT"],
            dtype=float,
        ),
    )

    optimization_result = optimize_target_return(
        mean_returns,
        covariance_matrix,
        constraints,
        target_return=0.11,
    )

    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(
        0.40,
        abs=1e-7,
    )
    assert portfolio_weights.weights["MSFT"] == pytest.approx(
        0.60,
        abs=1e-7,
    )


def test_target_return_rejects_infeasible_target():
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
        optimize_target_return(
            mean_returns,
            covariance_matrix,
            PortfolioConstraints(),
            target_return=0.20,
        )


def test_target_return_aligns_mean_returns_by_symbol():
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

    optimization_result = optimize_target_return(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        target_return=0.10,
    )

    assert optimization_result.portfolio_weights.weights[
        "AAPL"
    ] == pytest.approx(0.50, abs=1e-7)