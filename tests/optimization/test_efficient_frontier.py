import pandas as pd
import pytest

from quantportfolio.optimization.efficient_frontier import (
    build_efficient_frontier,
)
from quantportfolio.optimization.models import PortfolioConstraints


def test_efficient_frontier_builds_ordered_portfolios():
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

    frontier = build_efficient_frontier(
        mean_returns,
        covariance_matrix,
        PortfolioConstraints(),
        number_of_points=3,
    )

    assert len(frontier.points) == 3

    expected_returns = [
        point.expected_return
        for point in frontier.points
    ]

    assert expected_returns == sorted(expected_returns)
    assert frontier.points[0].expected_return == pytest.approx(
        0.0807692308,
        abs=1e-7,
    )
    assert frontier.points[-1].expected_return == pytest.approx(
        0.15,
        abs=1e-7,
    )
    assert frontier.points[-1].optimization_result.portfolio_weights.weights[
        "MSFT"
    ] == pytest.approx(1.0, abs=1e-7)


def test_efficient_frontier_respects_upper_bounds():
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
            [1.00, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        ),
    )

    frontier = build_efficient_frontier(
        mean_returns,
        covariance_matrix,
        constraints,
        number_of_points=3,
    )

    final_point = frontier.points[-1]

    assert final_point.expected_return == pytest.approx(
        0.11,
        abs=1e-7,
    )
    assert final_point.optimization_result.portfolio_weights.weights[
        "MSFT"
    ] == pytest.approx(0.60, abs=1e-7)


def test_efficient_frontier_rejects_less_than_two_points():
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

    with pytest.raises(
        ValueError,
        match="at least two points",
    ):
        build_efficient_frontier(
            mean_returns,
            covariance_matrix,
            PortfolioConstraints(),
            number_of_points=1,
        )


def test_efficient_frontier_rejects_missing_mean_return_symbol():
    mean_returns = pd.Series(
        [0.05],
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
        build_efficient_frontier(
            mean_returns,
            covariance_matrix,
            PortfolioConstraints(),
            number_of_points=3,
        )