import pandas as pd
import pytest

from quantportfolio.optimization.maximum_sharpe import (
    optimize_maximum_sharpe,
)
from quantportfolio.optimization.models import PortfolioConstraints


def test_maximum_sharpe_optimizes_tangency_portfolio():
    mean_returns = pd.Series(
        [0.10, 0.12],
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

    optimization_result = optimize_maximum_sharpe(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        risk_free_rate=0.02,
    )

    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(
        0.6428571429,
        abs=1e-7,
    )
    assert portfolio_weights.weights["MSFT"] == pytest.approx(
        0.3571428571,
        abs=1e-7,
    )
    assert optimization_result.objective_value == pytest.approx(
        0.5206833117,
        abs=1e-7,
    )


def test_maximum_sharpe_respects_upper_bounds():
    mean_returns = pd.Series(
        [0.10, 0.12],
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
            [0.50, 1.00],
            index=["AAPL", "MSFT"],
            dtype=float,
        ),
    )

    optimization_result = optimize_maximum_sharpe(
        mean_returns,
        covariance_matrix,
        constraints,
        risk_free_rate=0.02,
    )

    portfolio_weights = optimization_result.portfolio_weights

    assert optimization_result.success is True
    assert portfolio_weights.weights["AAPL"] == pytest.approx(0.50)
    assert portfolio_weights.weights["MSFT"] == pytest.approx(0.50)


def test_maximum_sharpe_aligns_mean_returns_by_symbol():
    mean_returns = pd.Series(
        [0.12, 0.10],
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

    optimization_result = optimize_maximum_sharpe(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        risk_free_rate=0.02,
    )

    assert optimization_result.portfolio_weights.weights[
        "AAPL"
    ] == pytest.approx(0.6428571429, abs=1e-7)


def test_maximum_sharpe_rejects_missing_mean_returns():
    mean_returns = pd.Series(
        [0.10],
        index=["AAPL"],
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

    with pytest.raises(ValueError, match="symbols must match"):
        optimize_maximum_sharpe(
            mean_returns,
            covariance_matrix,
            PortfolioConstraints(),
            risk_free_rate=0.02,
        )