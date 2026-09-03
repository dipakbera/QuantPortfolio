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


def test_calculate_annualized_return_uses_observation_frequency():
    returns = pd.Series(
        [0.10, 0.10],
        dtype=float,
    )

    result = calculate_annualized_return(
        returns,
        observations_per_year=12,
    )

    expected = (
        (1.10 * 1.10)
        ** (12 / 2)
        - 1.0
    )

    assert result == pytest.approx(expected)


def test_calculate_annualized_return_accepts_custom_frequency():
    returns = pd.Series(
        [0.01, 0.02, -0.01, 0.03],
        dtype=float,
    )

    result = calculate_annualized_return(
        returns,
        observations_per_year=4,
    )

    expected = (
        (1.01 * 1.02 * 0.99 * 1.03)
        ** (4 / 4)
        - 1.0
    )

    assert result == pytest.approx(expected)


def test_calculate_annualized_return_does_not_require_datetime_index():
    returns = pd.Series(
        [0.01, 0.02, 0.03],
        index=[
            "a",
            "b",
            "c",
        ],
        dtype=float,
    )

    result = calculate_annualized_return(
        returns,
        observations_per_year=3,
    )

    expected = (
        (1.01 * 1.02 * 1.03)
        - 1.0
    )

    assert result == pytest.approx(expected)


def test_calculate_annualized_return_rejects_invalid_frequency():
    returns = pd.Series(
        [0.01, 0.02],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="positive",
    ):
        calculate_annualized_return(
            returns,
            observations_per_year=0,
        )


@pytest.mark.parametrize(
    "observations_per_year",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
    ],
)
def test_calculate_annualized_return_rejects_non_finite_or_invalid_frequency(
    observations_per_year,
):
    returns = pd.Series(
        [0.01, 0.02],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="positive finite numeric",
    ):
        calculate_annualized_return(
            returns,
            observations_per_year=(
                observations_per_year
            ),
        )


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