import pandas as pd

# from quantportfolio.data.normalization import normalize_timestamps
from quantportfolio.data.normalization import (
    normalize_timestamps,
    sort_market_data,
)


def test_timestamp_is_normalized_to_utc():
    frame = pd.DataFrame(
        {
            "timestamp": ["2026-01-02T09:30:00-05:00"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        }
    )

    normalized = normalize_timestamps(frame)

    timestamp = normalized.loc[0, "timestamp"]

    assert timestamp == pd.Timestamp("2026-01-02T14:30:00+00:00")
    assert str(timestamp.tz) == "UTC"


def test_normalization_does_not_modify_original():
    frame = pd.DataFrame(
        {
            "timestamp": ["2026-01-02T09:30:00-05:00"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        }
    )

    original_timestamp = frame.loc[0, "timestamp"]

    normalize_timestamps(frame)

    assert frame.loc[0, "timestamp"] == original_timestamp

def test_market_data_is_sorted_by_timestamp_and_symbol():
    frame = pd.DataFrame(
        {
            "timestamp": [
                "2026-01-03T00:00:00+00:00",
                "2026-01-02T00:00:00+00:00",
                "2026-01-02T00:00:00+00:00",
            ],
            "symbol": ["B", "B", "A"],
            "open": [103.0, 100.0, 101.0],
            "high": [110.0, 105.0, 106.0],
            "low": [100.0, 95.0, 96.0],
            "close": [105.0, 102.0, 104.0],
            "volume": [1000, 900, 950],
        }
    )

    normalized = normalize_timestamps(frame)
    sorted_data = sort_market_data(normalized)

    assert sorted_data["symbol"].tolist() == ["A", "B", "B"]

    assert sorted_data["timestamp"].tolist() == [
        pd.Timestamp("2026-01-02T00:00:00+00:00"),
        pd.Timestamp("2026-01-02T00:00:00+00:00"),
        pd.Timestamp("2026-01-03T00:00:00+00:00"),
    ]

def test_sort_market_data_orders_by_symbol_then_timestamp():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-07",
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-06",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "AAPL",
                "MSFT",
            ],
            "close": [
                102.0,
                100.0,
                101.0,
                200.0,
            ],
        }
    )

    result = sort_market_data(data)

    expected_symbols = [
        "AAPL",
        "AAPL",
        "AAPL",
        "MSFT",
    ]

    expected_dates = pd.to_datetime(
        [
            "2026-01-05",
            "2026-01-06",
            "2026-01-07",
            "2026-01-06",
        ],
        utc=True,
    )

    assert result["symbol"].tolist() == expected_symbols
    assert result["timestamp"].tolist() == list(expected_dates)

def test_normalize_timestamps_produces_utc_timestamps():
    data = pd.DataFrame(
        {
            "timestamp": [
                "2026-01-05 09:30:00",
                "2026-01-06 09:30:00",
            ],
            "symbol": ["AAPL", "AAPL"],
            "open": [100.0, 101.0],
            "high": [101.0, 102.0],
            "low": [99.0, 100.0],
            "close": [100.5, 101.5],
            "volume": [1_000_000, 1_100_000],
        }
    )

    result = normalize_timestamps(data)

    assert isinstance(
        result["timestamp"].dtype,
        pd.DatetimeTZDtype,
    )

    assert str(result["timestamp"].dt.tz) == "UTC"