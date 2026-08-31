import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_maximum_drawdown_duration,
)


def test_maximum_drawdown_duration_counts_consecutive_underwater_observations():
    portfolio_value = pd.Series(
        [
            100.0,
            90.0,
            95.0,
            100.0,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=4,
            freq="B",
        ),
        name="portfolio_value",
        dtype=float,
    )

    result = calculate_maximum_drawdown_duration(
        portfolio_value
    )

    assert result == 2


def test_maximum_drawdown_duration_returns_longest_drawdown():
    portfolio_value = pd.Series(
        [
            100.0,
            95.0,
            101.0,
            99.0,
            98.0,
            97.0,
            102.0,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=7,
            freq="B",
        ),
        name="portfolio_value",
        dtype=float,
    )

    result = calculate_maximum_drawdown_duration(
        portfolio_value
    )

    assert result == 3


def test_maximum_drawdown_duration_counts_unrecovered_drawdown():
    portfolio_value = pd.Series(
        [
            100.0,
            90.0,
            92.0,
            95.0,
        ],
        index=pd.date_range(
            "2024-01-01",
            periods=4,
            freq="B",
        ),
        name="portfolio_value",
        dtype=float,
    )

    result = calculate_maximum_drawdown_duration(
        portfolio_value
    )

    assert result == 3


def test_maximum_drawdown_duration_resets_after_exact_recovery():
    portfolio_value = pd.Series(
        [
            100.0,
            90.0,
            100.0,
            95.0,
            100.0,
        ],
        dtype=float,
    )

    result = calculate_maximum_drawdown_duration(
        portfolio_value
    )

    assert result == 1


def test_maximum_drawdown_duration_is_zero_without_drawdown():
    portfolio_value = pd.Series(
        [
            100.0,
            101.0,
            102.0,
            103.0,
        ],
        dtype=float,
    )

    result = calculate_maximum_drawdown_duration(
        portfolio_value
    )

    assert result == 0


def test_maximum_drawdown_duration_handles_single_observation():
    portfolio_value = pd.Series(
        [100.0],
        dtype=float,
    )

    result = calculate_maximum_drawdown_duration(
        portfolio_value
    )

    assert result == 0


def test_maximum_drawdown_duration_rejects_non_series_input():
    with pytest.raises(
        ValueError,
        match="Portfolio value must be a pandas Series",
    ):
        calculate_maximum_drawdown_duration(
            [100.0, 90.0]
        )


def test_maximum_drawdown_duration_rejects_empty_series():
    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_maximum_drawdown_duration(
            pd.Series(dtype=float)
        )


def test_maximum_drawdown_duration_rejects_missing_values():
    portfolio_value = pd.Series(
        [
            100.0,
            None,
            90.0,
        ]
    )

    with pytest.raises(
        ValueError,
        match="missing",
    ):
        calculate_maximum_drawdown_duration(
            portfolio_value
        )


def test_maximum_drawdown_duration_rejects_non_finite_values():
    portfolio_value = pd.Series(
        [
            100.0,
            float("inf"),
        ]
    )

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        calculate_maximum_drawdown_duration(
            portfolio_value
        )


def test_maximum_drawdown_duration_rejects_non_positive_values():
    portfolio_value = pd.Series(
        [
            100.0,
            0.0,
        ]
    )

    with pytest.raises(
        ValueError,
        match="positive",
    ):
        calculate_maximum_drawdown_duration(
            portfolio_value
        )