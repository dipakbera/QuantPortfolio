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