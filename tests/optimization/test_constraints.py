import pandas as pd
import pytest

from quantportfolio.optimization.constraints import (
    validate_fully_invested,
)


def test_fully_invested_constraint_accepts_weights_that_sum_to_one():
    weights = pd.Series(
        [0.40, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    validate_fully_invested(weights)


def test_fully_invested_constraint_rejects_weights_below_one():
    weights = pd.Series(
        [0.40, 0.30, 0.20],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must sum to 1"):
        validate_fully_invested(weights)


def test_fully_invested_constraint_rejects_weights_above_one():
    weights = pd.Series(
        [0.50, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must sum to 1"):
        validate_fully_invested(weights)


def test_fully_invested_constraint_rejects_non_numeric_weights():
    weights = pd.Series(
        ["0.40", "0.30", "0.30"],
        index=["AAPL", "MSFT", "GOOG"],
    )

    with pytest.raises(ValueError, match="must be numeric"):
        validate_fully_invested(weights)