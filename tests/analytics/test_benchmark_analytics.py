import pandas as pd
import pytest

from quantportfolio.analytics.benchmark import (
    align_portfolio_and_benchmark_returns,
    calculate_active_returns,
    calculate_information_ratio,
    calculate_tracking_error,
)


def _build_portfolio_returns() -> pd.Series:
    index = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    return pd.Series(
        [
            0.010,
            0.020,
            -0.010,
            0.015,
        ],
        index=index,
        name="portfolio_return",
        dtype=float,
    )


def _build_benchmark_returns() -> pd.Series:
    index = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    return pd.Series(
        [
            0.005,
            0.010,
            -0.005,
            0.010,
        ],
        index=index,
        name="benchmark_return",
        dtype=float,
    )


def test_align_portfolio_and_benchmark_returns_returns_aligned_series():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    aligned_portfolio, aligned_benchmark = (
        align_portfolio_and_benchmark_returns(
            portfolio,
            benchmark,
        )
    )

    pd.testing.assert_index_equal(
        aligned_portfolio.index,
        aligned_benchmark.index,
    )

    assert len(aligned_portfolio) == 4
    assert len(aligned_benchmark) == 4


def test_align_portfolio_and_benchmark_returns_uses_common_timestamps():
    portfolio = _build_portfolio_returns()

    benchmark = _build_benchmark_returns().iloc[
        1:
    ]

    aligned_portfolio, aligned_benchmark = (
        align_portfolio_and_benchmark_returns(
            portfolio,
            benchmark,
        )
    )

    expected_index = portfolio.index[1:]

    pd.testing.assert_index_equal(
        aligned_portfolio.index,
        expected_index,
    )

    pd.testing.assert_index_equal(
        aligned_benchmark.index,
        expected_index,
    )


def test_align_portfolio_and_benchmark_returns_preserves_values():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    aligned_portfolio, aligned_benchmark = (
        align_portfolio_and_benchmark_returns(
            portfolio,
            benchmark,
        )
    )

    pd.testing.assert_series_equal(
        aligned_portfolio,
        portfolio,
    )

    pd.testing.assert_series_equal(
        aligned_benchmark,
        benchmark,
    )


def test_align_portfolio_and_benchmark_returns_rejects_no_overlap():
    portfolio = _build_portfolio_returns()

    benchmark = pd.Series(
        [0.01, 0.02],
        index=pd.date_range(
            "2025-01-01",
            periods=2,
            freq="B",
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="overlapping timestamps",
    ):
        align_portfolio_and_benchmark_returns(
            portfolio,
            benchmark,
        )


def test_align_portfolio_and_benchmark_returns_rejects_non_series_portfolio():
    with pytest.raises(
        ValueError,
        match="Portfolio returns must be a pandas Series",
    ):
        align_portfolio_and_benchmark_returns(
            [0.01, 0.02],
            _build_benchmark_returns(),
        )


def test_align_portfolio_and_benchmark_returns_rejects_non_series_benchmark():
    with pytest.raises(
        ValueError,
        match="Benchmark returns must be a pandas Series",
    ):
        align_portfolio_and_benchmark_returns(
            _build_portfolio_returns(),
            [0.01, 0.02],
        )


def test_align_portfolio_and_benchmark_returns_rejects_empty_portfolio():
    portfolio = pd.Series(
        [],
        dtype=float,
        index=pd.DatetimeIndex([]),
    )

    with pytest.raises(
        ValueError,
        match="Portfolio returns cannot be empty",
    ):
        align_portfolio_and_benchmark_returns(
            portfolio,
            _build_benchmark_returns(),
        )


def test_align_portfolio_and_benchmark_returns_rejects_empty_benchmark():
    benchmark = pd.Series(
        [],
        dtype=float,
        index=pd.DatetimeIndex([]),
    )

    with pytest.raises(
        ValueError,
        match="Benchmark returns cannot be empty",
    ):
        align_portfolio_and_benchmark_returns(
            _build_portfolio_returns(),
            benchmark,
        )


def test_align_portfolio_and_benchmark_returns_rejects_missing_values():
    portfolio = _build_portfolio_returns()
    portfolio.iloc[0] = None

    with pytest.raises(
        ValueError,
        match="Portfolio returns cannot contain missing values",
    ):
        align_portfolio_and_benchmark_returns(
            portfolio,
            _build_benchmark_returns(),
        )


def test_align_portfolio_and_benchmark_returns_rejects_non_datetime_index():
    portfolio = pd.Series(
        [0.01, 0.02],
        index=[0, 1],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Portfolio returns must have a DatetimeIndex",
    ):
        align_portfolio_and_benchmark_returns(
            portfolio,
            _build_benchmark_returns(),
        )


def test_align_portfolio_and_benchmark_returns_rejects_duplicate_timestamps():
    timestamp = pd.Timestamp(
        "2024-01-01"
    )

    portfolio = pd.Series(
        [0.01, 0.02],
        index=pd.DatetimeIndex(
            [
                timestamp,
                timestamp,
            ]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Portfolio returns index cannot contain duplicates",
    ):
        align_portfolio_and_benchmark_returns(
            portfolio,
            _build_benchmark_returns(),
        )


def test_calculate_active_returns_subtracts_benchmark():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    result = calculate_active_returns(
        portfolio,
        benchmark,
    )

    expected = pd.Series(
        [
            0.005,
            0.010,
            -0.005,
            0.005,
        ],
        index=portfolio.index,
        name="active_return",
        dtype=float,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )


def test_calculate_active_returns_aligns_timestamps():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns().iloc[
        1:
    ]

    result = calculate_active_returns(
        portfolio,
        benchmark,
    )

    assert result.index.equals(
        portfolio.index[1:]
    )


def test_calculate_tracking_error_matches_sample_standard_deviation():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    active_returns = (
        portfolio - benchmark
    )

    expected = float(
        active_returns.std(ddof=1)
        * (252 ** 0.5)
    )

    result = calculate_tracking_error(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(
        expected
    )


def test_calculate_tracking_error_accepts_custom_frequency():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    active_returns = (
        portfolio - benchmark
    )

    expected = float(
        active_returns.std(ddof=1)
        * (12 ** 0.5)
    )

    result = calculate_tracking_error(
        portfolio,
        benchmark,
        observations_per_year=12,
    )

    assert result == pytest.approx(
        expected
    )


def test_calculate_tracking_error_rejects_single_observation():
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
        [0.005],
        index=pd.DatetimeIndex(
            [timestamp]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="at least two observations",
    ):
        calculate_tracking_error(
            portfolio,
            benchmark,
        )


def test_calculate_tracking_error_rejects_invalid_frequency():
    with pytest.raises(
        ValueError,
        match="Observations per year",
    ):
        calculate_tracking_error(
            _build_portfolio_returns(),
            _build_benchmark_returns(),
            observations_per_year=0,
        )


def test_calculate_information_ratio_matches_active_return_over_tracking_error():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    active_returns = (
        portfolio - benchmark
    )

    annualized_active_return = float(
        active_returns.mean() * 252
    )

    tracking_error = float(
        active_returns.std(ddof=1)
        * (252 ** 0.5)
    )

    expected = (
        annualized_active_return
        / tracking_error
    )

    result = calculate_information_ratio(
        portfolio,
        benchmark,
    )

    assert result == pytest.approx(
        expected
    )


def test_calculate_information_ratio_accepts_custom_frequency():
    portfolio = _build_portfolio_returns()
    benchmark = _build_benchmark_returns()

    active_returns = (
        portfolio - benchmark
    )

    expected = float(
        (
            active_returns.mean() * 12
        )
        / (
            active_returns.std(ddof=1)
            * (12 ** 0.5)
        )
    )

    result = calculate_information_ratio(
        portfolio,
        benchmark,
        observations_per_year=12,
    )

    assert result == pytest.approx(
        expected
    )


def test_calculate_information_ratio_rejects_zero_tracking_error():
    portfolio = _build_portfolio_returns()

    benchmark = portfolio - 0.005

    with pytest.raises(
        ValueError,
        match="tracking error is zero",
    ):
        calculate_information_ratio(
            portfolio,
            benchmark,
        )