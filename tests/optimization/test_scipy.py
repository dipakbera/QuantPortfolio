import numpy as np
import pandas as pd
import pytest

from quantportfolio.optimization.models import PortfolioConstraints
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)


def test_scipy_constraints_preserve_requested_symbol_order():
    symbols = pd.Index(["GOOG", "AAPL", "MSFT"])
    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.10, 0.20, 0.30],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        ),
        upper_bounds=pd.Series(
            [0.40, 0.50, 0.60],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        ),
    )

    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        constraints,
    )

    pd.testing.assert_index_equal(
        scipy_constraints.symbols,
        symbols,
    )
    np.testing.assert_allclose(
        scipy_constraints.bounds.lb,
        [0.30, 0.10, 0.20],
    )
    np.testing.assert_allclose(
        scipy_constraints.bounds.ub,
        [0.60, 0.40, 0.50],
    )
    np.testing.assert_allclose(
        scipy_constraints.fully_invested.A,
        [[1.0, 1.0, 1.0]],
    )
    np.testing.assert_allclose(
        scipy_constraints.fully_invested.lb,
        [1.0],
    )
    np.testing.assert_allclose(
        scipy_constraints.fully_invested.ub,
        [1.0],
    )


def test_scipy_constraints_default_to_long_only_unbounded_weights():
    symbols = pd.Index(["AAPL", "MSFT"])

    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        PortfolioConstraints(),
    )

    np.testing.assert_allclose(
        scipy_constraints.bounds.lb,
        [0.0, 0.0],
    )
    np.testing.assert_array_equal(
        np.isposinf(scipy_constraints.bounds.ub),
        [True, True],
    )


def test_scipy_constraints_reject_missing_bound_symbols():
    symbols = pd.Index(["AAPL", "MSFT"])
    constraints = PortfolioConstraints(
        upper_bounds=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "GOOG"],
            dtype=float,
        ),
    )

    with pytest.raises(ValueError, match="symbols and upper bounds must match"):
        build_scipy_portfolio_constraints(
            symbols,
            constraints,
        )


def test_scipy_constraints_reject_incompatible_bound_pair():
    symbols = pd.Index(["AAPL", "MSFT"])
    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.60, 0.10],
            index=symbols,
            dtype=float,
        ),
        upper_bounds=pd.Series(
            [0.50, 0.50],
            index=symbols,
            dtype=float,
        ),
    )

    with pytest.raises(
        ValueError,
        match="cannot exceed upper bounds",
    ):
        build_scipy_portfolio_constraints(
            symbols,
            constraints,
        )