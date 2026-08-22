from numbers import Real

import numpy as np
import pandas as pd
from scipy.optimize import NonlinearConstraint, minimize

from quantportfolio.optimization._utilities import (
    align_mean_returns,
    build_feasible_initial_weights,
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


def optimize_target_volatility(
    mean_returns: pd.Series,
    covariance_matrix: pd.DataFrame,
    constraints: PortfolioConstraints,
    target_volatility: float,
    tolerance: float = 1e-12,
) -> OptimizationResult:
    """
    Maximize expected return at a required portfolio volatility.
    """
    if (
        not isinstance(target_volatility, Real)
        or isinstance(target_volatility, bool)
        or not np.isfinite(target_volatility)
        or target_volatility <= 0
    ):
        raise ValueError(
            "Target volatility must be a positive finite numeric value."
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

    def portfolio_volatility(weights: np.ndarray) -> float:
        variance = float(weights @ covariance @ weights)

        if variance < 0:
            return np.inf

        return float(np.sqrt(variance))

    feasibility_tolerance = max(tolerance, 1e-6)
    feasible_starting_weights: list[np.ndarray] = []

    for shift in range(len(symbols)):
        initial_weights = build_feasible_initial_weights(
            scipy_constraints,
            tolerance=tolerance,
            allocation_order=np.roll(
                np.arange(len(symbols)),
                -shift,
            ),
        )

        feasibility_result = minimize(
            fun=lambda weights: (
                portfolio_volatility(weights)
                - target_volatility
            ) ** 2,
            x0=initial_weights,
            method="SLSQP",
            bounds=scipy_constraints.bounds,
            constraints=[scipy_constraints.fully_invested],
            options={
                "ftol": tolerance,
                "maxiter": 1_000,
            },
        )

        if (
            feasibility_result.success
            and np.isclose(
                portfolio_volatility(feasibility_result.x),
                target_volatility,
                rtol=0.0,
                atol=feasibility_tolerance,
            )
        ):
            feasible_starting_weights.append(
                feasibility_result.x
            )

    diversified_initial_weights = np.mean(
        [
            build_feasible_initial_weights(
                scipy_constraints,
                tolerance=tolerance,
                allocation_order=np.roll(
                    np.arange(len(symbols)),
                    -shift,
                ),
            )
            for shift in range(len(symbols))
        ],
        axis=0,
    )

    diversified_feasibility_result = minimize(
        fun=lambda weights: (
            portfolio_volatility(weights)
            - target_volatility
        ) ** 2,
        x0=diversified_initial_weights,
        method="SLSQP",
        bounds=scipy_constraints.bounds,
        constraints=[scipy_constraints.fully_invested],
        options={
            "ftol": tolerance,
            "maxiter": 1_000,
        },
    )

    if (
        diversified_feasibility_result.success
        and np.isclose(
            portfolio_volatility(
                diversified_feasibility_result.x
            ),
            target_volatility,
            rtol=0.0,
            atol=feasibility_tolerance,
        )
    ):
        feasible_starting_weights.append(
            diversified_feasibility_result.x
        )


    if not feasible_starting_weights:
        raise ValueError(
            "Target volatility is infeasible under portfolio constraints."
        )

    target_volatility_constraint = NonlinearConstraint(
        fun=lambda weights: float(weights @ covariance @ weights),
        lb=target_volatility ** 2,
        ub=target_volatility ** 2,
    )

    best_result = None

    for starting_weights in feasible_starting_weights:
        result = minimize(
            fun=lambda weights: float(
                -(weights @ mean_return_values)
            ),
            x0=starting_weights,
            jac=lambda weights: -mean_return_values,
            method="SLSQP",
            bounds=scipy_constraints.bounds,
            constraints=[
                scipy_constraints.fully_invested,
                target_volatility_constraint,
            ],
            options={
                "ftol": tolerance,
                "maxiter": 1_000,
            },
        )

        if (
            result.success
            and (
                best_result is None
                or result.fun < best_result.fun
            )
        ):
            best_result = result

    if best_result is None:
        raise RuntimeError(
            "Target-volatility optimization failed for all feasible starts."
        )

    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            best_result.x,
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
        portfolio_volatility(
            portfolio_weights.weights.to_numpy()
        ),
        target_volatility,
        rtol=0.0,
        atol=feasibility_tolerance,
    ):
        raise RuntimeError(
            "Target-volatility optimization did not meet the target."
        )

    return OptimizationResult(
        portfolio_weights=portfolio_weights,
        objective_value=float(
            portfolio_weights.weights @ aligned_mean_returns
        ),
        success=bool(best_result.success),
        status=int(best_result.status),
        message=str(best_result.message),
        iterations=int(best_result.nit),
    )