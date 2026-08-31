import pandas as pd
import pytest

from quantportfolio.analytics.risk import (
    calculate_historical_var,
)


def _build_returns() -> pd.Series:
    return pd.Series(
        [
            -0.08,
            -0.04,
            -0.02,
            0.00,
            0.01,
            0.02,
            0.03,
            0.04,
            0.05,
            0.06,
        ],
        dtype=float,
        name="portfolio_return",
    )


def test_historical_var_matches_lower_tail_quantile():
    returns = _build_returns()

    confidence_level = 0.95

    expected_quantile = returns.quantile(
        1.0 - confidence_level
    )

    expected = max(
        0.0,
        -float(expected_quantile),
    )

    result = calculate_historical_var(
        returns,
        confidence_level=confidence_level,
    )

    assert result == pytest.approx(
        expected
    )


def test_historical_var_is_reported_as_positive_loss_magnitude():
    returns = pd.Series(
        [
            -0.10,
            -0.05,
            -0.02,
            0.01,
            0.02,
        ],
        dtype=float,
    )

    result = calculate_historical_var(
        returns,
        confidence_level=0.80,
    )

    assert result >= 0.0


def test_historical_var_returns_zero_when_tail_quantile_is_positive():
    returns = pd.Series(
        [
            0.01,
            0.02,
            0.03,
            0.04,
            0.05,
        ],
        dtype=float,
    )

    result = calculate_historical_var(
        returns,
        confidence_level=0.95,
    )

    assert result == pytest.approx(
        0.0
    )


def test_historical_var_changes_with_confidence_level():
    returns = _build_returns()

    var_90 = calculate_historical_var(
        returns,
        confidence_level=0.90,
    )

    var_95 = calculate_historical_var(
        returns,
        confidence_level=0.95,
    )

    assert var_95 >= var_90


def test_historical_var_rejects_non_series_input():
    with pytest.raises(
        ValueError,
        match="Returns must be a pandas Series",
    ):
        calculate_historical_var(
            [-0.01, 0.02]
        )


def test_historical_var_rejects_empty_returns():
    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_historical_var(
            pd.Series(dtype=float)
        )


def test_historical_var_rejects_non_numeric_returns():
    returns = pd.Series(
        [
            "0.01",
            "-0.02",
        ]
    )

    with pytest.raises(
        ValueError,
        match="numeric",
    ):
        calculate_historical_var(
            returns
        )


def test_historical_var_rejects_missing_returns():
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
        calculate_historical_var(
            returns
        )


def test_historical_var_rejects_non_finite_returns():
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
        calculate_historical_var(
            returns
        )


@pytest.mark.parametrize(
    "confidence_level",
    [
        0.0,
        1.0,
        -0.10,
        1.10,
    ],
)
def test_historical_var_rejects_invalid_confidence_level(
    confidence_level,
):
    with pytest.raises(
        ValueError,
        match="Confidence level",
    ):
        calculate_historical_var(
            _build_returns(),
            confidence_level=confidence_level,
        )


@pytest.mark.parametrize(
    "confidence_level",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_historical_var_rejects_non_finite_confidence_level(
    confidence_level,
):
    with pytest.raises(
        ValueError,
        match="Confidence level",
    ):
        calculate_historical_var(
            _build_returns(),
            confidence_level=confidence_level,
        )