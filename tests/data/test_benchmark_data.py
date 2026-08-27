from datetime import datetime

import pandas as pd
import pytest

from quantportfolio.data.benchmark import (
    load_benchmark_returns,
)
from quantportfolio.data.models import (
    MarketData,
)


class FakeBenchmarkDataSource:
    def get_daily_data(
        self,
        symbols,
        start,
        end,
    ):
        assert symbols == ["BENCH"]

        timestamps = pd.date_range(
            "2024-01-01",
            periods=4,
            freq="B",
            tz="UTC",
        )

        frame = pd.DataFrame(
            {
                "timestamp": timestamps,
                "symbol": [
                    "BENCH",
                    "BENCH",
                    "BENCH",
                    "BENCH",
                ],
                "open": [
                    100.0,
                    101.0,
                    103.0,
                    102.0,
                ],
                "high": [
                    101.0,
                    103.0,
                    104.0,
                    105.0,
                ],
                "low": [
                    99.0,
                    100.0,
                    101.0,
                    101.0,
                ],
                "close": [
                    100.0,
                    102.0,
                    101.0,
                    104.0,
                ],
                "volume": [
                    1_000,
                    1_100,
                    1_200,
                    1_300,
                ],
            }
        )

        return MarketData(
            frame=frame
        )


def _start():
    return datetime(
        2024,
        1,
        1,
    )


def _end():
    return datetime(
        2024,
        1,
        10,
    )


def test_load_benchmark_returns_returns_series():
    result = load_benchmark_returns(
        data_source=FakeBenchmarkDataSource(),
        symbol="BENCH",
        start=_start(),
        end=_end(),
    )

    assert isinstance(
        result,
        pd.Series,
    )


def test_load_benchmark_returns_calculates_close_to_close_returns():
    result = load_benchmark_returns(
        data_source=FakeBenchmarkDataSource(),
        symbol="BENCH",
        start=_start(),
        end=_end(),
    )

    expected_index = pd.DatetimeIndex(
        [
            pd.Timestamp(
                "2024-01-02",
                tz="UTC",
            ),
            pd.Timestamp(
                "2024-01-03",
                tz="UTC",
            ),
            pd.Timestamp(
                "2024-01-04",
                tz="UTC",
            ),
        ]
    )

    expected = pd.Series(
        [
            102.0 / 100.0 - 1.0,
            101.0 / 102.0 - 1.0,
            104.0 / 101.0 - 1.0,
        ],
        index=expected_index,
        name="benchmark_return",
        dtype=float,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )


def test_load_benchmark_returns_removes_initial_undefined_return():
    result = load_benchmark_returns(
        data_source=FakeBenchmarkDataSource(),
        symbol="BENCH",
        start=_start(),
        end=_end(),
    )

    assert len(result) == 3

    assert result.notna().all()


def test_load_benchmark_returns_has_datetime_index():
    result = load_benchmark_returns(
        data_source=FakeBenchmarkDataSource(),
        symbol="BENCH",
        start=_start(),
        end=_end(),
    )

    assert isinstance(
        result.index,
        pd.DatetimeIndex,
    )


def test_load_benchmark_returns_preserves_timezone():
    result = load_benchmark_returns(
        data_source=FakeBenchmarkDataSource(),
        symbol="BENCH",
        start=_start(),
        end=_end(),
    )

    assert result.index.tz is not None


def test_load_benchmark_returns_rejects_empty_symbol():
    with pytest.raises(
        ValueError,
        match="non-empty string",
    ):
        load_benchmark_returns(
            data_source=FakeBenchmarkDataSource(),
            symbol="",
            start=_start(),
            end=_end(),
        )


def test_load_benchmark_returns_rejects_whitespace_symbol():
    with pytest.raises(
        ValueError,
        match="non-empty string",
    ):
        load_benchmark_returns(
            data_source=FakeBenchmarkDataSource(),
            symbol="   ",
            start=_start(),
            end=_end(),
        )


def test_load_benchmark_returns_rejects_invalid_start():
    with pytest.raises(
        ValueError,
        match="Start must be a datetime",
    ):
        load_benchmark_returns(
            data_source=FakeBenchmarkDataSource(),
            symbol="BENCH",
            start="2024-01-01",
            end=_end(),
        )


def test_load_benchmark_returns_rejects_invalid_end():
    with pytest.raises(
        ValueError,
        match="End must be a datetime",
    ):
        load_benchmark_returns(
            data_source=FakeBenchmarkDataSource(),
            symbol="BENCH",
            start=_start(),
            end="2024-01-10",
        )


def test_load_benchmark_returns_rejects_start_after_end():
    with pytest.raises(
        ValueError,
        match="earlier than end",
    ):
        load_benchmark_returns(
            data_source=FakeBenchmarkDataSource(),
            symbol="BENCH",
            start=datetime(
                2024,
                1,
                10,
            ),
            end=datetime(
                2024,
                1,
                1,
            ),
        )


def test_load_benchmark_returns_rejects_equal_dates():
    date = datetime(
        2024,
        1,
        1,
    )

    with pytest.raises(
        ValueError,
        match="earlier than end",
    ):
        load_benchmark_returns(
            data_source=FakeBenchmarkDataSource(),
            symbol="BENCH",
            start=date,
            end=date,
        )


def test_load_benchmark_returns_rejects_invalid_data_source():
    with pytest.raises(
        ValueError,
        match="implement get_daily_data",
    ):
        load_benchmark_returns(
            data_source=object(),
            symbol="BENCH",
            start=_start(),
            end=_end(),
        )


def test_load_benchmark_returns_rejects_unexpected_symbol():
    class WrongSymbolDataSource:
        def get_daily_data(
            self,
            symbols,
            start,
            end,
        ):
            timestamps = pd.date_range(
                "2024-01-01",
                periods=3,
                freq="B",
                tz="UTC",
            )

            return MarketData(
                frame=pd.DataFrame(
                    {
                        "timestamp": timestamps,
                        "symbol": [
                            "OTHER",
                            "OTHER",
                            "OTHER",
                        ],
                        "open": [
                            100.0,
                            101.0,
                            102.0,
                        ],
                        "high": [
                            101.0,
                            102.0,
                            103.0,
                        ],
                        "low": [
                            99.0,
                            100.0,
                            101.0,
                        ],
                        "close": [
                            100.0,
                            101.0,
                            102.0,
                        ],
                        "volume": [
                            1000,
                            1100,
                            1200,
                        ],
                    }
                )
            )

    with pytest.raises(
        ValueError,
        match="exactly the requested symbol",
    ):
        load_benchmark_returns(
            data_source=WrongSymbolDataSource(),
            symbol="BENCH",
            start=_start(),
            end=_end(),
        )


def test_load_benchmark_returns_requires_two_price_observations():
    class SingleObservationDataSource:
        def get_daily_data(
            self,
            symbols,
            start,
            end,
        ):
            return MarketData(
                frame=pd.DataFrame(
                    {
                        "timestamp": [
                            pd.Timestamp(
                                "2024-01-01",
                                tz="UTC",
                            )
                        ],
                        "symbol": [
                            "BENCH"
                        ],
                        "open": [
                            100.0
                        ],
                        "high": [
                            101.0
                        ],
                        "low": [
                            99.0
                        ],
                        "close": [
                            100.0
                        ],
                        "volume": [
                            1000
                        ],
                    }
                )
            )

    with pytest.raises(
        ValueError,
        match="at least two price observations",
    ):
        load_benchmark_returns(
            data_source=SingleObservationDataSource(),
            symbol="BENCH",
            start=_start(),
            end=_end(),
        )