import pandas as pd
import pytest

from quantportfolio.backtesting.capital import (
    apply_transaction_cost,
    calculate_portfolio_value,
    calculate_portfolio_value_with_transaction_costs,
)

def test_portfolio_value_compounds_returns_from_initial_capital():
    portfolio_returns = pd.Series(
        [0.10, -0.05, 0.20],
        index=pd.date_range(
            "2024-01-01",
            periods=3,
            freq="B",
            tz="UTC",
        ),
        name="portfolio_return",
    )

    portfolio_value = calculate_portfolio_value(
        portfolio_returns,
        initial_capital=1_000.0,
    )

    expected = pd.Series(
        [
            1_100.0,
            1_045.0,
            1_254.0,
        ],
        index=portfolio_returns.index,
        name="portfolio_value",
    )

    pd.testing.assert_series_equal(
        portfolio_value,
        expected,
    )


def test_portfolio_value_preserves_return_index():
    index = pd.DatetimeIndex(
        [
            pd.Timestamp("2024-01-02", tz="UTC"),
            pd.Timestamp("2024-01-03", tz="UTC"),
        ],
        name="timestamp",
    )

    portfolio_returns = pd.Series(
        [0.01, 0.02],
        index=index,
        name="portfolio_return",
    )

    portfolio_value = calculate_portfolio_value(
        portfolio_returns,
        initial_capital=10_000.0,
    )

    assert portfolio_value.index.equals(index)
    assert portfolio_value.index.name == "timestamp"


def test_portfolio_value_rejects_empty_returns():
    portfolio_returns = pd.Series(
        dtype=float,
        name="portfolio_return",
    )

    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_portfolio_value(
            portfolio_returns,
            initial_capital=10_000.0,
        )


def test_portfolio_value_rejects_missing_returns():
    portfolio_returns = pd.Series(
        [0.01, None],
        index=pd.date_range(
            "2024-01-01",
            periods=2,
            freq="B",
            tz="UTC",
        ),
        name="portfolio_return",
    )

    with pytest.raises(
        ValueError,
        match="missing",
    ):
        calculate_portfolio_value(
            portfolio_returns,
            initial_capital=10_000.0,
        )


def test_portfolio_value_rejects_non_finite_returns():
    portfolio_returns = pd.Series(
        [0.01, float("inf")],
        index=pd.date_range(
            "2024-01-01",
            periods=2,
            freq="B",
            tz="UTC",
        ),
        name="portfolio_return",
    )

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        calculate_portfolio_value(
            portfolio_returns,
            initial_capital=10_000.0,
        )


def test_portfolio_value_rejects_non_positive_initial_capital():
    portfolio_returns = pd.Series(
        [0.01],
        index=pd.date_range(
            "2024-01-01",
            periods=1,
            freq="B",
            tz="UTC",
        ),
        name="portfolio_return",
    )

    with pytest.raises(
            ValueError,
            match="Initial capital",
    ):
        calculate_portfolio_value(
            portfolio_returns,
            initial_capital=0.0,
        )

def test_apply_transaction_cost_reduces_capital():
    capital = 1_000.0
    transaction_cost = 0.001

    capital_after_cost = apply_transaction_cost(
        capital,
        transaction_cost,
    )

    assert capital_after_cost == pytest.approx(999.0)


def test_apply_transaction_cost_with_zero_cost_preserves_capital():
    capital = 1_000.0

    capital_after_cost = apply_transaction_cost(
        capital,
        0.0,
    )

    assert capital_after_cost == pytest.approx(1_000.0)


def test_apply_transaction_cost_rejects_non_positive_capital():
    with pytest.raises(
        ValueError,
        match="Capital",
    ):
        apply_transaction_cost(
            0.0,
            0.001,
        )


def test_apply_transaction_cost_rejects_negative_transaction_cost():
    with pytest.raises(
        ValueError,
        match="Transaction cost",
    ):
        apply_transaction_cost(
            1_000.0,
            -0.001,
        )


def test_apply_transaction_cost_rejects_transaction_cost_greater_than_one():
    with pytest.raises(
        ValueError,
        match="Transaction cost",
    ):
        apply_transaction_cost(
            1_000.0,
            1.001,
        )

def test_portfolio_value_applies_transaction_cost_before_return():
    portfolio_returns = pd.Series(
        [0.10, 0.05],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp("2024-01-02", tz="UTC"),
                pd.Timestamp("2024-01-03", tz="UTC"),
            ],
            name="timestamp",
        ),
        name="portfolio_return",
    )

    transaction_costs = pd.Series(
        [0.001],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp("2024-01-02", tz="UTC"),
            ],
            name="timestamp",
        ),
        name="transaction_cost",
    )

    portfolio_value = (
        calculate_portfolio_value_with_transaction_costs(
            portfolio_returns,
            initial_capital=1_000.0,
            transaction_costs=transaction_costs,
        )
    )

    expected = pd.Series(
        [
            999.0 * 1.10,
            999.0 * 1.10 * 1.05,
        ],
        index=portfolio_returns.index,
        name="portfolio_value",
    )

    pd.testing.assert_series_equal(
        portfolio_value,
        expected,
    )