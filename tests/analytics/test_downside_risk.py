import math

import pandas as pd
import pytest

from quantportfolio.analytics.risk import (
    calculate_downside_deviation,
    calculate_sortino_ratio,
)


def _build_returns() -> pd.Series:
    return pd.Series(
        [
            0.02,
            -0.01,
            0.03,
            -0.02,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=4,
            freq="B",
        ),
        name="portfolio_return",
        dtype=float,
    )


def test_downside_deviation_uses_only_negative_deviations():
    returns = _build_returns()

    result = calculate_downside_deviation(
        returns,
        minimum_acceptable_return=0.0,
        observations_per_year=252,
    )

    expected_periodic = math.sqrt(
        (
            0.0 ** 2
            + (-0.01) ** 2
            + 0.0 ** 2
            + (-0.02) ** 2
        )
        / 4
    )

    expected = (
        expected_periodic
        * math.sqrt(252)
    )

    assert result == pytest.approx(
        expected
    )


def test_downside_deviation_is_zero_when_all_returns_exceed_target():
    returns = pd.Series(
        [
            0.01,
            0.02,
            0.03,
        ],
        dtype=float,
    )

    result = calculate_downside_deviation(
        returns,
        minimum_acceptable_return=0.0,
        observations_per_year=252,
    )

    assert result == pytest.approx(
        0.0
    )


def test_downside_deviation_respects_annual_minimum_acceptable_return():
    returns = pd.Series(
        [
            0.0,
            0.0,
        ],
        dtype=float,
    )

    annual_target = 0.10

    result = calculate_downside_deviation(
        returns,
        minimum_acceptable_return=annual_target,
        observations_per_year=252,
    )

    periodic_target = (
        (1.0 + annual_target)
        ** (1.0 / 252)
        - 1.0
    )

    expected = (
        periodic_target
        * math.sqrt(252)
    )

    assert result == pytest.approx(
        expected
    )


def test_downside_deviation_rejects_empty_returns():
    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_downside_deviation(
            pd.Series(dtype=float)
        )


def test_downside_deviation_rejects_missing_returns():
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
        calculate_downside_deviation(
            returns
        )


def test_downside_deviation_rejects_non_finite_returns():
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
        calculate_downside_deviation(
            returns
        )


@pytest.mark.parametrize(
    "minimum_acceptable_return",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_downside_deviation_rejects_non_finite_target(
    minimum_acceptable_return,
):
    with pytest.raises(
        ValueError,
        match="Minimum acceptable return",
    ):
        calculate_downside_deviation(
            _build_returns(),
            minimum_acceptable_return=(
                minimum_acceptable_return
            ),
        )


def test_downside_deviation_rejects_target_at_or_below_minus_one():
    with pytest.raises(
        ValueError,
        match="greater than -1",
    ):
        calculate_downside_deviation(
            _build_returns(),
            minimum_acceptable_return=-1.0,
        )


def test_downside_deviation_rejects_invalid_observations_per_year():
    with pytest.raises(
        ValueError,
        match="Observations per year",
    ):
        calculate_downside_deviation(
            _build_returns(),
            observations_per_year=0,
        )


def test_sortino_ratio_is_positive_for_positive_annualized_performance():
    result = calculate_sortino_ratio(
        _build_returns(),
        minimum_acceptable_return=0.0,
        observations_per_year=252,
    )

    assert result > 0.0


def test_sortino_ratio_uses_annual_minimum_acceptable_return():
    returns = pd.Series(
        [
            0.001,
            -0.001,
            0.002,
            -0.001,
        ],
        dtype=float,
    )

    zero_target = calculate_sortino_ratio(
        returns,
        minimum_acceptable_return=0.0,
        observations_per_year=252,
    )

    positive_target = calculate_sortino_ratio(
        returns,
        minimum_acceptable_return=0.05,
        observations_per_year=252,
    )

    assert (
        positive_target
        < zero_target
    )


def test_sortino_ratio_rejects_zero_downside_deviation():
    returns = pd.Series(
        [
            0.01,
            0.02,
            0.03,
        ],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Downside deviation cannot be zero",
    ):
        calculate_sortino_ratio(
            returns,
            minimum_acceptable_return=0.0,
            observations_per_year=252,
        )


def test_sortino_ratio_matches_explicit_formula():
    returns = _build_returns()

    observations_per_year = 252

    downside_deviation = (
        calculate_downside_deviation(
            returns,
            minimum_acceptable_return=0.0,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    annualized_return = (
        (1.0 + returns).prod()
        ** (
            observations_per_year
            / len(returns)
        )
        - 1.0
    )

    expected = (
        annualized_return
        / downside_deviation
    )

    result = calculate_sortino_ratio(
        returns,
        minimum_acceptable_return=0.0,
        observations_per_year=(
            observations_per_year
        ),
    )

    assert result == pytest.approx(
        expected
    )