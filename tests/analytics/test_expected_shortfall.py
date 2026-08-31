import pandas as pd
import pytest

from quantportfolio.analytics.risk import (
    calculate_historical_cvar,
)


def _build_returns() -> pd.Series:
    return pd.Series(
        [
            -0.10,
            -0.08,
            -0.05,
            -0.03,
            -0.01,
            0.00,
            0.01,
            0.02,
            0.03,
            0.04,
        ],
        dtype=float,
        name="portfolio_return",
    )


def test_historical_cvar_matches_average_tail_loss():
    returns = _build_returns()

    confidence_level = 0.80

    threshold = returns.quantile(
        1.0 - confidence_level
    )

    tail_returns = returns.loc[
        returns <= threshold
    ]

    expected = max(
        0.0,
        -float(tail_returns.mean()),
    )

    result = calculate_historical_cvar(
        returns,
        confidence_level=confidence_level,
    )

    assert result == pytest.approx(
        expected
    )


def test_historical_cvar_is_positive_loss_magnitude():
    result = calculate_historical_cvar(
        _build_returns(),
        confidence_level=0.95,
    )

    assert result >= 0.0


def test_historical_cvar_is_at_least_as_large_as_var_like_threshold():
    returns = _build_returns()

    confidence_level = 0.90

    threshold = float(
        returns.quantile(
            1.0 - confidence_level
        )
    )

    var_magnitude = max(
        0.0,
        -threshold,
    )

    cvar = calculate_historical_cvar(
        returns,
        confidence_level=confidence_level,
    )

    assert cvar >= var_magnitude


def test_historical_cvar_returns_zero_when_tail_average_is_positive():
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

    result = calculate_historical_cvar(
        returns,
        confidence_level=0.95,
    )

    assert result == pytest.approx(
        0.0
    )


def test_historical_cvar_changes_with_confidence_level():
    returns = _build_returns()

    cvar_80 = calculate_historical_cvar(
        returns,
        confidence_level=0.80,
    )

    cvar_95 = calculate_historical_cvar(
        returns,
        confidence_level=0.95,
    )

    assert cvar_95 >= cvar_80


def test_historical_cvar_rejects_non_series_input():
    with pytest.raises(
        ValueError,
        match="Returns must be a pandas Series",
    ):
        calculate_historical_cvar(
            [-0.01, 0.02]
        )


def test_historical_cvar_rejects_empty_returns():
    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_historical_cvar(
            pd.Series(dtype=float)
        )


def test_historical_cvar_rejects_non_numeric_returns():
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
        calculate_historical_cvar(
            returns
        )


def test_historical_cvar_rejects_missing_returns():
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
        calculate_historical_cvar(
            returns
        )


def test_historical_cvar_rejects_non_finite_returns():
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
        calculate_historical_cvar(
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
def test_historical_cvar_rejects_invalid_confidence_level(
    confidence_level,
):
    with pytest.raises(
        ValueError,
        match="Confidence level",
    ):
        calculate_historical_cvar(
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
def test_historical_cvar_rejects_non_finite_confidence_level(
    confidence_level,
):
    with pytest.raises(
        ValueError,
        match="Confidence level",
    ):
        calculate_historical_cvar(
            _build_returns(),
            confidence_level=confidence_level,
        )