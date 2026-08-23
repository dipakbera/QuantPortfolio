import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_drawdown,
    calculate_maximum_drawdown,
    calculate_total_return,
)


def test_calculate_total_return_compounds_returns():
    returns = pd.Series(
        [0.10, 0.20, -0.10],
        index=pd.date_range(
            "2024-01-01",
            periods=3,
            freq="B",
        ),
    )

    result = calculate_total_return(returns)

    expected = (1.10 * 1.20 * 0.90) - 1.0

    assert result == pytest.approx(expected)


def test_calculate_total_return_rejects_empty_series():
    returns = pd.Series(dtype=float)

    with pytest.raises(ValueError, match="cannot be empty"):
        calculate_total_return(returns)


def test_calculate_total_return_rejects_missing_values():
    returns = pd.Series(
        [0.10, None, 0.05],
        dtype=float,
    )

    with pytest.raises(ValueError, match="missing"):
        calculate_total_return(returns)


def test_calculate_total_return_rejects_non_finite_values():
    returns = pd.Series(
        [0.10, float("inf"), 0.05],
        dtype=float,
    )

    with pytest.raises(ValueError, match="finite"):
        calculate_total_return(returns)


def test_calculate_total_return_rejects_non_numeric_values():
    returns = pd.Series(
        ["0.10", "0.05"],
    )

    with pytest.raises(ValueError, match="numeric"):
        calculate_total_return(returns)


def test_calculate_annualized_return_uses_elapsed_years():
    returns = pd.Series(
        [0.10, 0.10],
        index=pd.DatetimeIndex(
            [
                "2021-01-01",
                "2022-01-01",
            ]
        ),
    )

    result = calculate_annualized_return(returns)

    expected = (1.10 * 1.10) ** (1.0 / 1.0) - 1.0

    assert result == pytest.approx(expected)


def test_calculate_annualized_return_rejects_insufficient_time_span():
    returns = pd.Series(
        [0.10],
        index=pd.DatetimeIndex(
            ["2024-01-01"],
        ),
    )

    with pytest.raises(ValueError, match="at least two"):
        calculate_annualized_return(returns)


def test_calculate_annualized_return_rejects_non_datetime_index():
    returns = pd.Series(
        [0.10, 0.20],
        index=["a", "b"],
    )

    with pytest.raises(ValueError, match="DatetimeIndex"):
        calculate_annualized_return(returns)


def test_calculate_drawdown_from_portfolio_value():
    portfolio_value = pd.Series(
        [100.0, 110.0, 105.0, 120.0, 100.0],
        index=pd.date_range(
            "2024-01-01",
            periods=5,
            freq="B",
        ),
    )

    result = calculate_drawdown(portfolio_value)

    expected = pd.Series(
        [
            0.0,
            0.0,
            105.0 / 110.0 - 1.0,
            0.0,
            100.0 / 120.0 - 1.0,
        ],
        index=portfolio_value.index,
        name="drawdown",
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )


def test_calculate_drawdown_preserves_index():
    index = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
    )

    portfolio_value = pd.Series(
        [100.0, 90.0, 95.0],
        index=index,
    )

    result = calculate_drawdown(portfolio_value)

    pd.testing.assert_index_equal(
        result.index,
        index,
    )


def test_calculate_drawdown_rejects_empty_series():
    portfolio_value = pd.Series(dtype=float)

    with pytest.raises(ValueError, match="cannot be empty"):
        calculate_drawdown(portfolio_value)


def test_calculate_drawdown_rejects_non_positive_values():
    portfolio_value = pd.Series(
        [100.0, 0.0, 110.0],
    )

    with pytest.raises(
        ValueError,
        match="positive",
    ):
        calculate_drawdown(portfolio_value)


def test_calculate_maximum_drawdown_returns_worst_drawdown():
    portfolio_value = pd.Series(
        [100.0, 110.0, 105.0, 120.0, 100.0],
        index=pd.date_range(
            "2024-01-01",
            periods=5,
            freq="B",
        ),
    )

    result = calculate_maximum_drawdown(
        portfolio_value
    )

    expected = 100.0 / 120.0 - 1.0

    assert result == pytest.approx(expected)


def test_calculate_maximum_drawdown_is_zero_for_monotonic_growth():
    portfolio_value = pd.Series(
        [100.0, 110.0, 120.0, 130.0],
    )

    result = calculate_maximum_drawdown(
        portfolio_value
    )

    assert result == pytest.approx(0.0)