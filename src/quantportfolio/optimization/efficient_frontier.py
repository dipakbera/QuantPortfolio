import math

import numpy as np
import pandas as pd
from scipy.optimize import linprog

from quantportfolio.optimization._utilities import (
    align_mean_returns,
    validate_covariance_matrix,
)

from quantportfolio.optimization.minimum_variance import (
    optimize_minimum_variance,
)
from quantportfolio.optimization.models import (
    EfficientFrontier,
    EfficientFrontierPoint,
    PortfolioConstraints,
)
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)
from quantportfolio.optimization.target_return import (
    optimize_target_return,
)


def build_efficient_frontier(
    mean_returns: pd.Series,
    covariance_matrix: pd.DataFrame,
    constraints: PortfolioConstraints,
    number_of_points: int,
    tolerance: float = 1e-12,
) -> EfficientFrontier:
    """
    Build efficient portfolios from minimum variance to maximum return.
    """
    if (
        not isinstance(number_of_points, int)
        or isinstance(number_of_points, bool)
        or number_of_points < 2
    ):
        raise ValueError(
            "Efficient frontier requires at least two points."
        )

    aligned_covariance = validate_covariance_matrix(
        covariance_matrix,
        tolerance=tolerance,
    )
    symbols = aligned_covariance.index
    aligned_mean_returns = align_mean_returns(
        mean_returns,
        symbols,
    )

    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        constraints,
        tolerance=tolerance,
    )

    minimum_variance_result = optimize_minimum_variance(
        aligned_covariance,
        constraints,
        tolerance=tolerance,
    )
    minimum_variance_weights = (
        minimum_variance_result.portfolio_weights.weights
    )
    minimum_return = float(
        minimum_variance_weights @ aligned_mean_returns
    )

    maximum_return_result = linprog(
        c=-aligned_mean_returns.to_numpy(dtype=float),
        A_eq=np.ones((1, len(symbols))),
        b_eq=np.array([1.0]),
        bounds=list(
            zip(
                scipy_constraints.bounds.lb,
                scipy_constraints.bounds.ub,
            )
        ),
        method="highs",
    )

    if not maximum_return_result.success:
        raise RuntimeError(
            "Unable to determine the maximum feasible return: "
            f"{maximum_return_result.message}"
        )

    maximum_return = float(-maximum_return_result.fun)

    target_returns = np.linspace(
        minimum_return,
        maximum_return,
        number_of_points,
    )

    points: list[EfficientFrontierPoint] = []

    for index, target_return in enumerate(target_returns):
        if index == 0:
            optimization_result = minimum_variance_result
        else:
            optimization_result = optimize_target_return(
                aligned_mean_returns,
                aligned_covariance,
                constraints,
                target_return=float(target_return),
                tolerance=tolerance,
            )

        portfolio_weights = (
            optimization_result.portfolio_weights.weights
        )
        expected_return = float(
            portfolio_weights @ aligned_mean_returns
        )

        if optimization_result.objective_value < 0:
            raise RuntimeError(
                "Efficient-frontier portfolio variance cannot be negative."
            )

        points.append(
            EfficientFrontierPoint(
                target_return=float(target_return),
                expected_return=expected_return,
                volatility=math.sqrt(
                    optimization_result.objective_value
                ),
                optimization_result=optimization_result,
            )
        )

    return EfficientFrontier(points=tuple(points))