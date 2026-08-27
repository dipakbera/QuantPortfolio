import pandas as pd
import pytest

from quantportfolio.analytics.benchmark import (
    calculate_alpha,
    calculate_beta,
)


def _build_benchmark_returns() -> pd.Series:
    index = pd.date_range(
        "2024-01-01",
        periods=5,
        freq="B",
    )

    return pd.Series(
        [
            -0.02,
            -0.01,
            0.00,
            0.01,
            0.02,
        ],
        index=index,
        name="benchmark_return",
        dtype=float,
    )


def test_calculate_beta_equals_one_for_identical_returns():
    benchmark = _build_benchmark_returns()

    portfolio = benchmark.copy()
    portfolio.name = "portfolio_return"

    result = calculate_beta(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(1.0)


def test_calculate_beta_matches_known_linear_relationship():
    benchmark = _build_benchmark_returns()

    portfolio = (
        2.0 * benchmark
        + 0.001
    )

    portfolio.name = "portfolio_return"

    result = calculate_beta(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(
        2.0
    )


def test_calculate_beta_can_be_less_than_one():
    benchmark = _build_benchmark_returns()

    portfolio = (
        0.5 * benchmark
        + 0.002
    )

    result = calculate_beta(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(
        0.5
    )


def test_calculate_beta_can_be_negative():
    benchmark = _build_benchmark_returns()

    portfolio = (
        -1.5 * benchmark
        + 0.001
    )

    result = calculate_beta(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(
        -1.5
    )


def test_calculate_beta_aligns_common_timestamps():
    benchmark = _build_benchmark_returns()

    portfolio = (
        2.0 * benchmark
        + 0.001
    ).iloc[1:]

    result = calculate_beta(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(
        2.0
    )


def test_calculate_beta_rejects_single_observation():
    timestamp = pd.Timestamp(
        "2024-01-01"
    )

    portfolio = pd.Series(
        [0.01],
        index=pd.DatetimeIndex(
            [timestamp]
        ),
        dtype=float,
    )

    benchmark = pd.Series(
        [0.02],
        index=pd.DatetimeIndex(
            [timestamp]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="at least two observations",
    ):
        calculate_beta(
            portfolio,
            benchmark,
        )


def test_calculate_beta_rejects_zero_benchmark_variance():
    index = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    portfolio = pd.Series(
        [
            0.01,
            0.02,
            -0.01,
            0.03,
        ],
        index=index,
        dtype=float,
    )

    benchmark = pd.Series(
        [
            0.01,
            0.01,
            0.01,
            0.01,
        ],
        index=index,
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="benchmark variance is zero",
    ):
        calculate_beta(
            portfolio,
            benchmark,
        )


def test_calculate_alpha_is_zero_for_identical_returns():
    benchmark = _build_benchmark_returns()

    portfolio = benchmark.copy()

    result = calculate_alpha(
        portfolio,
        benchmark,
        risk_free_rate=0.0,
        observations_per_year=252,
    )

    assert result == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_calculate_alpha_matches_known_zero_risk_free_relationship():
    benchmark = _build_benchmark_returns()

    periodic_alpha = 0.001

    portfolio = (
        1.5 * benchmark
        + periodic_alpha
    )

    result = calculate_alpha(
        portfolio,
        benchmark,
        risk_free_rate=0.0,
        observations_per_year=252,
    )

    expected = (
        periodic_alpha * 252
    )

    assert result == pytest.approx(
        expected
    )


def test_calculate_alpha_accepts_custom_frequency():
    benchmark = _build_benchmark_returns()

    periodic_alpha = 0.002

    portfolio = (
        1.25 * benchmark
        + periodic_alpha
    )

    result = calculate_alpha(
        portfolio,
        benchmark,
        risk_free_rate=0.0,
        observations_per_year=12,
    )

    assert result == pytest.approx(
        periodic_alpha * 12
    )


def test_calculate_alpha_uses_annual_risk_free_rate():
    benchmark = _build_benchmark_returns()

    beta = 0.5
    risk_free_rate = 0.12
    observations_per_year = 12

    periodic_risk_free = (
        (1.0 + risk_free_rate)
        ** (
            1.0
            / observations_per_year
        )
        - 1.0
    )

    periodic_alpha = 0.002

    portfolio = (
        periodic_risk_free
        + beta
        * (
            benchmark
            - periodic_risk_free
        )
        + periodic_alpha
    )

    result = calculate_alpha(
        portfolio,
        benchmark,
        risk_free_rate=risk_free_rate,
        observations_per_year=(
            observations_per_year
        ),
    )

    assert result == pytest.approx(
        periodic_alpha
        * observations_per_year
    )


def test_calculate_alpha_rejects_invalid_risk_free_rate():
    benchmark = _build_benchmark_returns()

    portfolio = benchmark.copy()

    with pytest.raises(
        ValueError,
        match="Risk-free rate",
    ):
        calculate_alpha(
            portfolio,
            benchmark,
            risk_free_rate=float("inf"),
        )


def test_calculate_alpha_rejects_risk_free_rate_at_or_below_minus_one():
    benchmark = _build_benchmark_returns()

    portfolio = benchmark.copy()

    with pytest.raises(
        ValueError,
        match="greater than -1",
    ):
        calculate_alpha(
            portfolio,
            benchmark,
            risk_free_rate=-1.0,
        )


def test_calculate_alpha_rejects_invalid_frequency():
    benchmark = _build_benchmark_returns()

    portfolio = benchmark.copy()

    with pytest.raises(
        ValueError,
        match="Observations per year",
    ):
        calculate_alpha(
            portfolio,
            benchmark,
            observations_per_year=0,
        )