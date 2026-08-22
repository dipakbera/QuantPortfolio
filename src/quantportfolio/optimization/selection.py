from numbers import Real

import numpy as np

from quantportfolio.optimization.models import (
    EfficientFrontier,
    EfficientFrontierPoint,
)


def _require_frontier_points(
    frontier: EfficientFrontier,
) -> tuple[EfficientFrontierPoint, ...]:
    if not frontier.points:
        raise ValueError(
            "Efficient frontier must contain at least one point."
        )

    return frontier.points


def select_minimum_volatility(
    frontier: EfficientFrontier,
) -> EfficientFrontierPoint:
    """
    Select the lowest-volatility portfolio on the frontier.
    """
    points = _require_frontier_points(frontier)

    return min(
        points,
        key=lambda point: point.volatility,
    )


def select_maximum_return(
    frontier: EfficientFrontier,
) -> EfficientFrontierPoint:
    """
    Select the highest-expected-return portfolio on the frontier.
    """
    points = _require_frontier_points(frontier)

    return max(
        points,
        key=lambda point: point.expected_return,
    )


def select_maximum_sharpe(
    frontier: EfficientFrontier,
    risk_free_rate: float = 0.0,
) -> EfficientFrontierPoint:
    """
    Select the frontier portfolio with the highest Sharpe ratio.
    """
    if (
        not isinstance(risk_free_rate, Real)
        or isinstance(risk_free_rate, bool)
        or not np.isfinite(risk_free_rate)
    ):
        raise ValueError(
            "Risk-free rate must be a finite numeric value."
        )

    points = _require_frontier_points(frontier)

    if any(point.volatility <= 0 for point in points):
        raise ValueError(
            "Frontier portfolio volatility must be positive."
        )

    return max(
        points,
        key=lambda point: (
            point.expected_return - risk_free_rate
        ) / point.volatility,
    )