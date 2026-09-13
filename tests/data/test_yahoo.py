import pandas as pd
import pytest

from quantportfolio.data.sources.yahoo import YahooDataSource
from quantportfolio.data.exceptions import (
    SymbolDataUnavailableError,
)

def test_yahoo_reports_only_missing_requested_symbols():
    columns = pd.MultiIndex.from_tuples(
        [
            ("Close", "AAA"),
            ("Close", "BBB"),
            ("High", "AAA"),
            ("High", "BBB"),
            ("Low", "AAA"),
            ("Low", "BBB"),
            ("Open", "AAA"),
            ("Open", "BBB"),
            ("Volume", "AAA"),
            ("Volume", "BBB"),
        ],
        names=[
            "Price",
            "Ticker",
        ],
    )

    data = pd.DataFrame(
        [
            [
                100.0,
                200.0,
                101.0,
                201.0,
                99.0,
                199.0,
                100.0,
                200.0,
                1_000_000,
                2_000_000,
            ],
            [
                102.0,
                202.0,
                103.0,
                203.0,
                101.0,
                201.0,
                102.0,
                202.0,
                1_100_000,
                2_100_000,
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

    with pytest.raises(
        SymbolDataUnavailableError,
    ) as exc_info:
        YahooDataSource._to_canonical_format(
            data,
            requested_symbols=[
                "AAA",
                "BBB",
                "MISSING",
            ],
        )

    assert exc_info.value.symbols == [
        "MISSING",
    ]

def test_yahoo_reports_symbol_with_all_nan_ohlcv_as_unavailable():
    columns = pd.MultiIndex.from_tuples(
        [
            ("Close", "AAA"),
            ("Close", "EMPTY"),
            ("High", "AAA"),
            ("High", "EMPTY"),
            ("Low", "AAA"),
            ("Low", "EMPTY"),
            ("Open", "AAA"),
            ("Open", "EMPTY"),
            ("Volume", "AAA"),
            ("Volume", "EMPTY"),
        ],
        names=[
            "Price",
            "Ticker",
        ],
    )

    data = pd.DataFrame(
        [
            [
                100.0,
                float("nan"),
                101.0,
                float("nan"),
                99.0,
                float("nan"),
                100.0,
                float("nan"),
                1_000_000,
                float("nan"),
            ],
            [
                102.0,
                float("nan"),
                103.0,
                float("nan"),
                101.0,
                float("nan"),
                102.0,
                float("nan"),
                1_100_000,
                float("nan"),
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

    with pytest.raises(
        SymbolDataUnavailableError,
    ) as exc_info:
        YahooDataSource._to_canonical_format(
            data,
            requested_symbols=[
                "AAA",
                "EMPTY",
            ],
        )

    assert exc_info.value.symbols == [
        "EMPTY",
    ]


def test_yahoo_single_symbol_mapping():
    columns = pd.MultiIndex.from_tuples(
        [
            ("Adj Close", "AAPL"),
            ("Close", "AAPL"),
            ("High", "AAPL"),
            ("Low", "AAPL"),
            ("Open", "AAPL"),
            ("Volume", "AAPL"),
        ],
        names=["Price", "Ticker"],
    )

    data = pd.DataFrame(
        [
            [99.0, 100.0, 101.0, 98.0, 99.5, 1_000_000],
            [100.0, 102.0, 103.0, 99.0, 100.0, 1_100_000],
        ],
        index=pd.DatetimeIndex(
            ["2026-01-05", "2026-01-06"],
            name="Date",
        ),
        columns=columns,
    )

    # result = YahooDataSource._to_canonical_format(data)
    result = YahooDataSource._to_canonical_format(
        data,
        requested_symbols=["AAPL"],
    )

    assert tuple(result.columns) == (
        "timestamp",
        "symbol",
        "open",
        "high",
        "low",
        "close",
        "volume",
    )

    assert result["symbol"].tolist() == ["AAPL", "AAPL"]

    assert result["close"].tolist() == [100.0, 102.0]

    assert result["open"].tolist() == [99.5, 100.0]

    assert result["volume"].tolist() == [1_000_000, 1_100_000]


def test_yahoo_multiple_symbol_mapping():
    columns = pd.MultiIndex.from_tuples(
        [
            ("Adj Close", "AAPL"),
            ("Adj Close", "MSFT"),
            ("Close", "AAPL"),
            ("Close", "MSFT"),
            ("High", "AAPL"),
            ("High", "MSFT"),
            ("Low", "AAPL"),
            ("Low", "MSFT"),
            ("Open", "AAPL"),
            ("Open", "MSFT"),
            ("Volume", "AAPL"),
            ("Volume", "MSFT"),
        ],
        names=["Price", "Ticker"],
    )

    data = pd.DataFrame(
        [
            [
                99.0, 199.0,
                100.0, 200.0,
                101.0, 201.0,
                98.0, 198.0,
                99.5, 199.5,
                1_000_000, 2_000_000,
            ],
            [
                100.0, 200.0,
                102.0, 202.0,
                103.0, 203.0,
                99.0, 199.0,
                100.0, 200.0,
                1_100_000, 2_100_000,
            ],
        ],
        index=pd.DatetimeIndex(
            ["2026-01-05", "2026-01-06"],
            name="Date",
        ),
        columns=columns,
    )

    # result = YahooDataSource._to_canonical_format(data)

    result = YahooDataSource._to_canonical_format(
        data,
        requested_symbols=["AAPL", "MSFT"],
    )

    assert len(result) == 4

    assert set(result["symbol"]) == {"AAPL", "MSFT"}

    aapl = result[result["symbol"] == "AAPL"].reset_index(drop=True)
    msft = result[result["symbol"] == "MSFT"].reset_index(drop=True)

    assert aapl["close"].tolist() == [100.0, 102.0]
    assert msft["close"].tolist() == [200.0, 202.0]

    assert aapl["volume"].tolist() == [1_000_000, 1_100_000]
    assert msft["volume"].tolist() == [2_000_000, 2_100_000]


def test_yahoo_rejects_symbol_with_no_usable_data():
    columns = pd.MultiIndex.from_tuples(
        [
            ("Close", "AAPL"),
            ("Close", "INVALID"),
            ("High", "AAPL"),
            ("High", "INVALID"),
            ("Low", "AAPL"),
            ("Low", "INVALID"),
            ("Open", "AAPL"),
            ("Open", "INVALID"),
            ("Volume", "AAPL"),
            ("Volume", "INVALID"),
        ],
        names=[
            "Price",
            "Ticker",
        ],
    )

    data = pd.DataFrame(
        [
            [
                100.0,
                float("nan"),
                101.0,
                float("nan"),
                98.0,
                float("nan"),
                99.5,
                float("nan"),
                1_000_000,
                float("nan"),
            ],
            [
                102.0,
                float("nan"),
                103.0,
                float("nan"),
                99.0,
                float("nan"),
                100.0,
                float("nan"),
                1_100_000,
                float("nan"),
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

    with pytest.raises(
        SymbolDataUnavailableError,
        match="INVALID",
    ) as exc_info:
        YahooDataSource._to_canonical_format(
            data,
            requested_symbols=[
                "AAPL",
                "INVALID",
            ],
        )

    assert exc_info.value.symbols == [
        "INVALID",
    ]