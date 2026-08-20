from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint

from quantportfolio.optimization.models import PortfolioConstraints


@dataclass(frozen=True)
class ScipyPortfolioConstraints:
    """
    SciPy-native constraints and bounds in a defined symbol order.
    """
    symbols: pd.Index
    bounds: Bounds
    fully_invested: LinearConstraint


def _align_bound(
    symbols: pd.Index,
    bound: pd.Series,
    bound_name: str,
) -> np.ndarray:
    if not bound.index.is_unique:
        raise ValueError(
            f"Portfolio {bound_name}-bound symbols must be unique."
        )

    if not pd.api.types.is_numeric_dtype(bound):
        raise ValueError(
            f"Portfolio {bound_name} bounds must be numeric."
        )

    if bound.isna().any():
        raise ValueError(
            f"Portfolio {bound_name} bounds cannot contain missing values."
        )

    if (
        not symbols.isin(bound.index).all()
        or not bound.index.isin(symbols).all()
    ):
        raise ValueError(
            f"Portfolio symbols and {bound_name} bounds must match."
        )

    return bound.reindex(symbols).to_numpy(dtype=float)


def build_scipy_portfolio_constraints(
    symbols: pd.Index,
    constraints: PortfolioConstraints,
    tolerance: float = 1e-12,
) -> ScipyPortfolioConstraints:
    """
    Convert a symbol-indexed investment mandate to SciPy constraints.
    """
    if not symbols.is_unique:
        raise ValueError(
            "Optimization symbols must be unique."
        )

    if len(symbols) == 0:
        raise ValueError(
            "Optimization symbols cannot be empty."
        )

    lower_bounds = np.zeros(len(symbols))
    upper_bounds = np.full(len(symbols), np.inf)

    if constraints.lower_bounds is not None:
        lower_bounds = _align_bound(
            symbols,
            constraints.lower_bounds,
            "lower",
        )

    if constraints.upper_bounds is not None:
        upper_bounds = _align_bound(
            symbols,
            constraints.upper_bounds,
            "upper",
        )

    if (lower_bounds < 0).any():
        raise ValueError(
            "Portfolio lower bounds must be non-negative."
        )

    if (upper_bounds < 0).any():
        raise ValueError(
            "Portfolio upper bounds must be non-negative."
        )

    if (lower_bounds > upper_bounds + tolerance).any():
        raise ValueError(
            "Portfolio lower bounds cannot exceed upper bounds."
        )

    if lower_bounds.sum() > 1.0 + tolerance:
        raise ValueError(
            "Portfolio lower bounds cannot support a fully invested portfolio."
        )

    if upper_bounds.sum() < 1.0 - tolerance:
        raise ValueError(
            "Portfolio upper bounds cannot support a fully invested portfolio."
        )

    fully_invested = LinearConstraint(
        np.ones((1, len(symbols))),
        lb=np.array([1.0]),
        ub=np.array([1.0]),
    )

    return ScipyPortfolioConstraints(
        symbols=symbols,
        bounds=Bounds(lower_bounds, upper_bounds),
        fully_invested=fully_invested,
    )