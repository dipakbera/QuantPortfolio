import pandas as pd
import pytest

from quantportfolio.optimization.constraints import (
    validate_fully_invested, validate_long_only,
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

def test_long_only_constraint_accepts_zero_and_positive_weights():
    weights = pd.Series(
        [0.50, 0.50, 0.00],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    validate_long_only(weights)


def test_long_only_constraint_rejects_negative_weights():
    weights = pd.Series(
        [0.60, 0.50, -0.10],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must be non-negative"):
        validate_long_only(weights)


def test_long_only_constraint_rejects_non_numeric_weights():
    weights = pd.Series(
        ["0.50", "0.50", "0.00"],
        index=["AAPL", "MSFT", "GOOG"],
    )

    with pytest.raises(ValueError, match="must be numeric"):
        validate_long_only(weights)


def test_long_only_constraint_rejects_missing_weights():
    weights = pd.Series(
        [0.50, float("nan"), 0.50],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="cannot contain missing values"):
        validate_long_only(weights)