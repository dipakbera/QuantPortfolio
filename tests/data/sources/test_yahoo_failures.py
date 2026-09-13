from datetime import datetime

import pandas as pd
import pytest

from quantportfolio.data.exceptions import (
    DataSourceUnavailableError,
    SymbolDataUnavailableError,
)
from quantportfolio.data.sources.yahoo import (
    YahooDataSource,
)


def test_yahoo_data_source_translates_download_failure(
    monkeypatch,
):
    def failing_download(*args, **kwargs):
        raise RuntimeError(
            "network failure"
        )

    monkeypatch.setattr(
        "quantportfolio.data.sources.yahoo.yf.download",
        failing_download,
    )

    source = YahooDataSource()

    with pytest.raises(
        DataSourceUnavailableError,
        match=(
            "Yahoo Finance could not complete "
            "the market-data request"
        ),
    ):
        source.get_daily_data(
            symbols=[
                "RELIANCE.NS",
            ],
            start=datetime(
                2024,
                1,
                1,
            ),
            end=datetime(
                2024,
                12,
                31,
            ),
        )


def test_yahoo_data_source_rejects_empty_download(
    monkeypatch,
):
    def empty_download(*args, **kwargs):
        return pd.DataFrame()

    monkeypatch.setattr(
        "quantportfolio.data.sources.yahoo.yf.download",
        empty_download,
    )

    source = YahooDataSource()

    with pytest.raises(
        SymbolDataUnavailableError,
    ) as exc_info:
        source.get_daily_data(
            symbols=[
                "INVALID_SYMBOL",
            ],
            start=datetime(
                2024,
                1,
                1,
            ),
            end=datetime(
                2024,
                12,
                31,
            ),
        )

    assert (
        exc_info.value.symbols
        == [
            "INVALID_SYMBOL",
        ]
    )