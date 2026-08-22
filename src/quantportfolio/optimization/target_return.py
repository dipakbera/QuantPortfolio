from numbers import Real

import numpy as np
import pandas as pd
from scipy.optimize import LinearConstraint, linprog, minimize

from quantportfolio.optimization._utilities import (
    align_mean_returns,
    validate_covariance_matrix,
)
from quantportfolio.optimization.constraints import (
    validate_portfolio_constraints,
)
from quantportfolio.optimization.models import (
    OptimizationResult,
    PortfolioConstraints,
)
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)
from quantportfolio.portfolio.models import PortfolioWeights


def optimize_target_return(
    mean_returns: pd.Series,
    covariance_matrix: pd.DataFrame,
    constraints: PortfolioConstraints,
    target_return: float,
    tolerance: float = 1e-12,
) -> OptimizationResult:
    """
    Minimize variance subject to a required expected portfolio return.
    """
    if (
        not isinstance(target_return, Real)
        or isinstance(target_return, bool)
        or not np.isfinite(target_return)
    ):
        raise ValueError(
            "Target return must be a finite numeric value."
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

    covariance = aligned_covariance.to_numpy(dtype=float)
    mean_return_values = aligned_mean_returns.to_numpy(dtype=float)

    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        constraints,
        tolerance=tolerance,
    )

    feasibility_result = linprog(
        c=np.zeros(len(symbols)),
        A_eq=np.vstack(
            [
                np.ones(len(symbols)),
                mean_return_values,
            ]
        ),
        b_eq=np.array([1.0, target_return]),
        bounds=list(
            zip(
                scipy_constraints.bounds.lb,
                scipy_constraints.bounds.ub,
            )
        ),
        method="highs",
    )

    if not feasibility_result.success:
        raise ValueError(
            "Target return is infeasible under portfolio constraints."
        )

    target_return_constraint = LinearConstraint(
        mean_return_values.reshape(1, -1),
        lb=np.array([target_return]),
        ub=np.array([target_return]),
    )

    result = minimize(
        fun=lambda weights: float(weights @ covariance @ weights),
        x0=feasibility_result.x,
        jac=lambda weights: 2.0 * covariance @ weights,
        method="SLSQP",
        bounds=scipy_constraints.bounds,
        constraints=[
            scipy_constraints.fully_invested,
            target_return_constraint,
        ],
        options={
            "ftol": tolerance,
            "maxiter": 1_000,
        },
    )

    if not result.success:
        raise RuntimeError(
            "Target-return optimization failed: "
            f"{result.message}"
        )

    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            result.x,
            index=symbols,
            dtype=float,
        )
    )

    validate_portfolio_constraints(
        portfolio_weights.weights,
        constraints,
        tolerance=tolerance,
    )

    if not np.isclose(
        portfolio_weights.weights @ aligned_mean_returns,
        target_return,
        rtol=0.0,
        atol=tolerance,
    ):
        raise RuntimeError(
            "Target-return optimization did not meet the target return."
        )

    return OptimizationResult(
        portfolio_weights=portfolio_weights,
        objective_value=float(result.fun),
        success=bool(result.success),
        status=int(result.status),
        message=str(result.message),
        iterations=int(result.nit),
    )