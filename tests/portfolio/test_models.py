import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights

import pytest

from quantportfolio.portfolio.validation import validate_portfolio_weights


def test_portfolio_weights_store_symbol_indexed_weights():
    weights = pd.Series(
        [0.40, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    portfolio_weights = PortfolioWeights(weights=weights)

    pd.testing.assert_series_equal(
        portfolio_weights.weights,
        weights,
    )



def test_portfolio_weights_must_sum_to_one():
    weights = pd.Series(
        [0.40, 0.30, 0.30],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    portfolio_weights = PortfolioWeights(weights=weights)

    validate_portfolio_weights(portfolio_weights)


def test_portfolio_weights_reject_wrong_sum():
    weights = pd.Series(
        [0.40, 0.30, 0.20],
        index=["AAPL", "MSFT", "GOOG"],
        dtype=float,
    )

    portfolio_weights = PortfolioWeights(weights=weights)

    with pytest.raises(
        ValueError,
        match="must sum to 1",
    ):
        validate_portfolio_weights(portfolio_weights)


def test_portfolio_weights_reject_duplicate_symbols():
    weights = pd.Series(
        [0.50, 0.50],
        index=["AAPL", "AAPL"],
        dtype=float,
    )

    portfolio_weights = PortfolioWeights(weights=weights)

    with pytest.raises(
        ValueError,
        match="unique symbols",
    ):
        validate_portfolio_weights(portfolio_weights)


def test_portfolio_weights_reject_missing_values():
    weights = pd.Series(
        [0.50, float("nan")],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    portfolio_weights = PortfolioWeights(weights=weights)

    with pytest.raises(
        ValueError,
        match="missing values",
    ):
        validate_portfolio_weights(portfolio_weights)