import pandas as pd
import pytest

from quantportfolio.optimization.constraints import (
    validate_portfolio_constraints,
)
from quantportfolio.optimization.models import PortfolioConstraints


def test_portfolio_constraints_accept_valid_complete_mandate():
    weights = pd.Series(
        [0.20, 0.35, 0.45],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.10, 0.20, 0.30],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        ),
        upper_bounds=pd.Series(
            [0.30, 0.40, 0.50],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        ),
    )

    validate_portfolio_constraints(weights, constraints)


def test_portfolio_constraints_enforce_fully_invested_long_only_by_default():
    weights = pd.Series(
        [0.60, 0.50, -0.10],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must be non-negative"):
        validate_portfolio_constraints(
            weights,
            PortfolioConstraints(),
        )


def test_portfolio_constraints_reject_lower_bound_above_upper_bound():
    weights = pd.Series(
        [0.40, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.50, 0.10, 0.10],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        ),
        upper_bounds=pd.Series(
            [0.40, 0.50, 0.50],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        ),
    )

    with pytest.raises(
        ValueError,
        match="cannot exceed upper bounds",
    ):
        validate_portfolio_constraints(weights, constraints)


def test_portfolio_constraints_reject_incomplete_bound_symbols():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.10, 0.10],
            index=["AAPL", "MSFT"],
            dtype=float,
        ),
        upper_bounds=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "GOOG"],
            dtype=float,
        ),
    )

    with pytest.raises(ValueError, match="symbols must match"):
        validate_portfolio_constraints(weights, constraints)