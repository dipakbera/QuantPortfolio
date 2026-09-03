import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
)
from quantportfolio.analytics.risk import (
    calculate_calmar_ratio,
)

def test_calmar_ratio_respects_custom_frequency():
    returns = _build_returns()

    observations_per_year = 12

    wealth = (
        1.0 + returns
    ).cumprod()

    wealth.name = "portfolio_value"

    annualized_return = (
        calculate_annualized_return(
            returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    maximum_drawdown = (
        calculate_maximum_drawdown(
            wealth
        )
    )

    expected = (
        annualized_return
        / abs(maximum_drawdown)
    )

    result = calculate_calmar_ratio(
        returns,
        observations_per_year=(
            observations_per_year
        ),
    )

    assert result == pytest.approx(
        expected
    )

def _build_returns() -> pd.Series:
    return pd.Series(
        [
            0.02,
            -0.01,
            0.03,
            -0.02,
            0.01,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=5,
            freq="B",
        ),
        name="portfolio_return",
        dtype=float,
    )


def test_calmar_ratio_matches_explicit_formula():
    returns = _build_returns()

    wealth = (
        1.0 + returns
    ).cumprod()

    wealth.name = "portfolio_value"

    annualized_return = (
        calculate_annualized_return(
            returns
        )
    )

    maximum_drawdown = (
        calculate_maximum_drawdown(
            wealth
        )
    )

    expected = (
        annualized_return
        / abs(maximum_drawdown)
    )

    result = calculate_calmar_ratio(
        returns
    )

    assert result == pytest.approx(
        expected
    )


def test_calmar_ratio_is_positive_when_annualized_return_is_positive():
    result = calculate_calmar_ratio(
        _build_returns()
    )

    assert result > 0.0


def test_calmar_ratio_is_negative_when_annualized_return_is_negative():
    returns = pd.Series(
        [
            -0.02,
            0.01,
            -0.03,
            0.005,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=4,
            freq="B",
        ),
        dtype=float,
    )

    result = calculate_calmar_ratio(
        returns
    )

    assert result < 0.0


def test_calmar_ratio_rejects_zero_maximum_drawdown():
    returns = pd.Series(
        [
            0.01,
            0.02,
            0.03,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=3,
            freq="B",
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Maximum drawdown cannot be zero",
    ):
        calculate_calmar_ratio(
            returns
        )


def test_calmar_ratio_rejects_empty_returns():
    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_calmar_ratio(
            pd.Series(dtype=float)
        )


def test_calmar_ratio_rejects_missing_returns():
    returns = pd.Series(
        [
            0.01,
            None,
        ]
    )

    with pytest.raises(
        ValueError,
        match="missing",
    ):
        calculate_calmar_ratio(
            returns
        )


def test_calmar_ratio_rejects_non_finite_returns():
    returns = pd.Series(
        [
            0.01,
            float("inf"),
        ]
    )

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        calculate_calmar_ratio(
            returns
        )


def test_calmar_ratio_rejects_return_at_or_below_minus_one():
    returns = pd.Series(
        [
            0.01,
            -1.0,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=2,
            freq="B",
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="greater than -1",
    ):
        calculate_calmar_ratio(
            returns
        )