import pandas as pd
import pytest

from quantportfolio.optimization.models import (
    EfficientFrontier,
    EfficientFrontierPoint,
    OptimizationResult,
)
from quantportfolio.optimization.selection import (
    select_maximum_return,
    select_maximum_sharpe,
    select_minimum_volatility,
)
from quantportfolio.portfolio.models import PortfolioWeights


def _make_frontier_point(
    expected_return: float,
    volatility: float,
) -> EfficientFrontierPoint:
    optimization_result = OptimizationResult(
        portfolio_weights=PortfolioWeights(
            weights=pd.Series(
                [1.0],
                index=["AAPL"],
                dtype=float,
            )
        ),
        objective_value=volatility ** 2,
        success=True,
        status=0,
        message="Optimization terminated successfully",
        iterations=1,
    )

    return EfficientFrontierPoint(
        target_return=expected_return,
        expected_return=expected_return,
        volatility=volatility,
        optimization_result=optimization_result,
    )


def test_select_minimum_volatility_returns_lowest_risk_point():
    low_risk = _make_frontier_point(0.10, 0.15)
    frontier = EfficientFrontier(
        points=(
            _make_frontier_point(0.08, 0.20),
            low_risk,
            _make_frontier_point(0.13, 0.25),
        )
    )

    selected = select_minimum_volatility(frontier)

    assert selected == low_risk


def test_select_maximum_return_returns_highest_return_point():
    highest_return = _make_frontier_point(0.13, 0.25)
    frontier = EfficientFrontier(
        points=(
            _make_frontier_point(0.08, 0.20),
            _make_frontier_point(0.10, 0.15),
            highest_return,
        )
    )

    selected = select_maximum_return(frontier)

    assert selected == highest_return


def test_select_maximum_sharpe_returns_highest_risk_adjusted_return():
    highest_sharpe = _make_frontier_point(0.10, 0.15)
    frontier = EfficientFrontier(
        points=(
            _make_frontier_point(0.08, 0.20),
            highest_sharpe,
            _make_frontier_point(0.13, 0.25),
        )
    )

    selected = select_maximum_sharpe(
        frontier,
        risk_free_rate=0.02,
    )

    assert selected == highest_sharpe


def test_selection_rejects_empty_frontier():
    frontier = EfficientFrontier(points=())

    with pytest.raises(
        ValueError,
        match="must contain at least one point",
    ):
        select_minimum_volatility(frontier)