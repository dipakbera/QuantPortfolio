import pandas as pd

from quantportfolio.data.models import MarketData
from quantportfolio.data.pipeline import prepare_market_data


def test_prepare_market_data_returns_market_data():
    frame = pd.DataFrame(
        {
            "timestamp": [
                "2026-01-03T00:00:00-05:00",
                "2026-01-02T00:00:00-05:00",
            ],
            "symbol": ["TEST", "TEST"],
            "open": [103.0, 100.0],
            "high": [110.0, 105.0],
            "low": [100.0, 95.0],
            "close": [105.0, 102.0],
            "volume": [1000, 900],
        }
    )

    result = prepare_market_data(frame)

    assert isinstance(result, MarketData)

    assert result.frame["timestamp"].tolist() == [
        pd.Timestamp("2026-01-02T05:00:00+00:00"),
        pd.Timestamp("2026-01-03T05:00:00+00:00"),
    ]

    assert result.frame["symbol"].tolist() == ["TEST", "TEST"]


def test_prepare_market_data_does_not_modify_input():
    frame = pd.DataFrame(
        {
            "timestamp": ["2026-01-02T00:00:00-05:00"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        }
    )

    original = frame.copy()

    prepare_market_data(frame)

    pd.testing.assert_frame_equal(frame, original)

def test_prepare_market_data_produces_canonical_columns():
    frame = pd.DataFrame(
        {
            "timestamp": ["2026-01-02T00:00:00+00:00"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        }
    )

    result = prepare_market_data(frame)

    assert tuple(result.frame.columns) == (
        "timestamp",
        "symbol",
        "open",
        "high",
        "low",
        "close",
        "volume",
    )