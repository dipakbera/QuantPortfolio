from datetime import datetime

import pandas as pd
import pytest

from quantportfolio.data.exceptions import (
    DataSourceUnavailableError,
)
from quantportfolio.data.sources.yahoo import (
    YahooDataSource,
)


def _sample_download_frame() -> pd.DataFrame:
    columns = pd.MultiIndex.from_tuples(
        [
            ("Close", "AAA"),
            ("High", "AAA"),
            ("Low", "AAA"),
            ("Open", "AAA"),
            ("Volume", "AAA"),
        ],
        names=[
            "Price",
            "Ticker",
        ],
    )

    return pd.DataFrame(
        [
            [
                100.0,
                101.0,
                99.0,
                100.0,
                1_000_000,
            ],
            [
                101.0,
                102.0,
                100.0,
                101.0,
                1_100_000,
            ],
        ],
        index=pd.DatetimeIndex(
            [
                "2026-01-05",
                "2026-01-06",
            ],
            name="Date",
        ),
        columns=columns,
    )


def test_yahoo_retries_transient_download_failure(
    monkeypatch,
):
    calls = 0

    def flaky_download(
        *args,
        **kwargs,
    ):
        nonlocal calls
        calls += 1

        if calls < 3:
            raise RuntimeError(
                "temporary failure"
            )

        return _sample_download_frame()

    monkeypatch.setattr(
        "quantportfolio.data.sources.yahoo.yf.download",
        flaky_download,
    )

    source = YahooDataSource(
        max_retries=2
    )

    result = source.get_daily_data(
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

    assert calls == 3
    assert result is not None


def test_yahoo_raises_after_retry_limit(
    monkeypatch,
):
    calls = 0

    def failing_download(
        *args,
        **kwargs,
    ):
        nonlocal calls
        calls += 1

        raise RuntimeError(
            "temporary failure"
        )

    monkeypatch.setattr(
        "quantportfolio.data.sources.yahoo.yf.download",
        failing_download,
    )

    source = YahooDataSource(
        max_retries=2
    )

    with pytest.raises(
        DataSourceUnavailableError,
        match="3 attempt",
    ):
        source.get_daily_data(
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

    assert calls == 3


def test_yahoo_zero_retries_makes_single_attempt(
    monkeypatch,
):
    calls = 0

    def failing_download(
        *args,
        **kwargs,
    ):
        nonlocal calls
        calls += 1

        raise RuntimeError(
            "failure"
        )

    monkeypatch.setattr(
        "quantportfolio.data.sources.yahoo.yf.download",
        failing_download,
    )

    source = YahooDataSource(
        max_retries=0
    )

    with pytest.raises(
        DataSourceUnavailableError,
    ):
        source.get_daily_data(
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

    assert calls == 1


def test_yahoo_rejects_negative_retry_count():
    with pytest.raises(
        ValueError,
        match="max_retries",
    ):
        YahooDataSource(
            max_retries=-1
        )