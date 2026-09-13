from datetime import datetime

import pandas as pd

from quantportfolio.data.models import (
    MarketData,
)
from quantportfolio.data.sources.cache import (
    CachingDataSource,
)


class CountingDataSource:
    def __init__(self) -> None:
        self.calls = 0

    def get_daily_data(
        self,
        symbols,
        start,
        end,
    ) -> MarketData:
        self.calls += 1

        rows = []

        for symbol in symbols:
            rows.append(
                {
                    "timestamp": pd.Timestamp(
                        "2026-01-05",
                        tz="UTC",
                    ),
                    "symbol": symbol,
                    "open": 100.0,
                    "high": 101.0,
                    "low": 99.0,
                    "close": 100.0,
                    "volume": 1_000_000,
                }
            )

        return MarketData(
            pd.DataFrame(
                rows
            )
        )


def test_cache_delegates_first_request():
    source = CountingDataSource()

    cached = CachingDataSource(
        source
    )

    cached.get_daily_data(
        symbols=["AAA"],
        start=datetime(
            2026,
            1,
            1,
        ),
        end=datetime(
            2026,
            1,
            10,
        ),
    )

    assert source.calls == 1


def test_cache_reuses_identical_request():
    source = CountingDataSource()

    cached = CachingDataSource(
        source
    )

    start = datetime(
        2026,
        1,
        1,
    )

    end = datetime(
        2026,
        1,
        10,
    )

    cached.get_daily_data(
        symbols=[
            "AAA",
            "BBB",
        ],
        start=start,
        end=end,
    )

    cached.get_daily_data(
        symbols=[
            "AAA",
            "BBB",
        ],
        start=start,
        end=end,
    )

    assert source.calls == 1


def test_cache_keeps_different_requests_separate():
    source = CountingDataSource()

    cached = CachingDataSource(
        source
    )

    start = datetime(
        2026,
        1,
        1,
    )

    end = datetime(
        2026,
        1,
        10,
    )

    cached.get_daily_data(
        symbols=["AAA"],
        start=start,
        end=end,
    )

    cached.get_daily_data(
        symbols=["BBB"],
        start=start,
        end=end,
    )

    assert source.calls == 2


def test_cache_returns_independent_objects():
    source = CountingDataSource()

    cached = CachingDataSource(
        source
    )

    start = datetime(
        2026,
        1,
        1,
    )

    end = datetime(
        2026,
        1,
        10,
    )

    first = cached.get_daily_data(
        symbols=["AAA"],
        start=start,
        end=end,
    )

    second = cached.get_daily_data(
        symbols=["AAA"],
        start=start,
        end=end,
    )

    assert first is not second