import pandas as pd
import pytest

from quantportfolio.optimization.constraints import (
    validate_fully_invested, validate_long_only, validate_upper_bounds, validate_lower_bounds,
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

def test_upper_bounds_accept_weights_within_symbol_aligned_caps():
    weights = pd.Series(
        [0.20, 0.35, 0.45],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    upper_bounds = pd.Series(
        [0.45, 0.20, 0.35],
        index=["GOOG", "AAPL", "MSFT"],
        dtype=float,
    )

    validate_upper_bounds(weights, upper_bounds)


def test_upper_bounds_reject_weight_above_its_cap():
    weights = pd.Series(
        [0.25, 0.35, 0.40],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    upper_bounds = pd.Series(
        [0.20, 0.40, 0.50],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="exceed their upper bounds"):
        validate_upper_bounds(weights, upper_bounds)


def test_upper_bounds_reject_mismatched_symbols():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    upper_bounds = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="symbols must match"):
        validate_upper_bounds(weights, upper_bounds)


def test_upper_bounds_reject_non_numeric_bounds():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    upper_bounds = pd.Series(
        ["0.60", "0.60"],
        index=["AAPL", "MSFT"],
    )

    with pytest.raises(ValueError, match="must be numeric"):
        validate_upper_bounds(weights, upper_bounds)


def test_upper_bounds_reject_negative_bounds():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    upper_bounds = pd.Series(
        [-0.10, 1.10],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must be non-negative"):
        validate_upper_bounds(weights, upper_bounds)


def test_upper_bounds_reject_infeasible_fully_invested_mandate():
    weights = pd.Series(
        [0.40, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    upper_bounds = pd.Series(
        [0.30, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="cannot support a fully invested portfolio",
    ):
        validate_upper_bounds(weights, upper_bounds)

def test_lower_bounds_accept_weights_above_symbol_aligned_floors():
    weights = pd.Series(
        [0.20, 0.35, 0.45],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    lower_bounds = pd.Series(
        [0.40, 0.10, 0.30],
        index=["GOOG", "AAPL", "MSFT"],
        dtype=float,
    )

    validate_lower_bounds(weights, lower_bounds)


def test_lower_bounds_reject_weight_below_its_floor():
    weights = pd.Series(
        [0.10, 0.40, 0.50],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    lower_bounds = pd.Series(
        [0.20, 0.20, 0.20],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="fall below their lower bounds"):
        validate_lower_bounds(weights, lower_bounds)


def test_lower_bounds_reject_mismatched_symbols():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    lower_bounds = pd.Series(
        [0.10, 0.10],
        index=["AAPL", "GOOG"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="symbols must match"):
        validate_lower_bounds(weights, lower_bounds)


def test_lower_bounds_reject_non_numeric_bounds():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    lower_bounds = pd.Series(
        ["0.10", "0.10"],
        index=["AAPL", "MSFT"],
    )

    with pytest.raises(ValueError, match="must be numeric"):
        validate_lower_bounds(weights, lower_bounds)


def test_lower_bounds_reject_negative_bounds():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "MSFT"],
        dtype=float,
    )
    lower_bounds = pd.Series(
        [-0.10, 0.10],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must be non-negative"):
        validate_lower_bounds(weights, lower_bounds)


def test_lower_bounds_reject_infeasible_fully_invested_mandate():
    weights = pd.Series(
        [0.40, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )
    lower_bounds = pd.Series(
        [0.40, 0.40, 0.40],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="cannot support a fully invested portfolio",
    ):
        validate_lower_bounds(weights, lower_bounds)