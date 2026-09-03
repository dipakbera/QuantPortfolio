import numpy as np
import pandas as pd
from scipy.optimize import minimize

from quantportfolio.optimization.constraints import (
    validate_portfolio_constraints,
)
from quantportfolio.optimization.models import (
    PortfolioConstraints,
)
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)


def project_weights_to_constraints(
    target_weights: pd.Series,
    constraints: PortfolioConstraints,
    tolerance: float = 1e-12,
) -> PortfolioWeights:
    """
    Project target portfolio weights onto the feasible
    fully-invested bounded portfolio region.

    The solution minimizes squared distance from the
    unconstrained target weights.
    """

    if not isinstance(
        target_weights,
        pd.Series,
    ):
        raise ValueError(
            "Target weights must be a pandas Series."
        )

    if target_weights.empty:
        raise ValueError(
            "Target weights cannot be empty."
        )

    if not target_weights.index.is_unique:
        raise ValueError(
            "Target weight symbols must be unique."
        )

    if not pd.api.types.is_numeric_dtype(
        target_weights
    ):
        raise ValueError(
            "Target weights must be numeric."
        )

    if target_weights.isna().any():
        raise ValueError(
            "Target weights cannot contain missing values."
        )

    values = target_weights.to_numpy(
        dtype=float
    )

    if not np.isfinite(values).all():
        raise ValueError(
            "Target weights must be finite."
        )

    symbols = target_weights.index

    scipy_constraints = (
        build_scipy_portfolio_constraints(
            symbols,
            constraints,
            tolerance=tolerance,
        )
    )

    def objective(
        weights: np.ndarray,
    ) -> float:
        difference = (
            weights - values
        )

        return float(
            difference @ difference
        )

    initial_weights = (
        scipy_constraints.bounds.lb.astype(
            float
        )
    )

    remaining = (
        1.0 - initial_weights.sum()
    )

    capacity = (
        scipy_constraints.bounds.ub
        - initial_weights
    )

    if remaining > tolerance:
        total_capacity = float(
            capacity.sum()
        )

        if total_capacity <= tolerance:
            raise ValueError(
                "Portfolio bounds cannot support "
                "a fully invested portfolio."
            )

        initial_weights = (
            initial_weights
            + remaining
            * capacity
            / total_capacity
        )

    result = minimize(
        fun=objective,
        x0=initial_weights,
        method="SLSQP",
        bounds=scipy_constraints.bounds,
        constraints=[
            scipy_constraints.fully_invested
        ],
        options={
            "ftol": tolerance,
            "maxiter": 1_000,
        },
    )

    if not result.success:
        raise RuntimeError(
            "Weight projection failed: "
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

    return portfolio_weights