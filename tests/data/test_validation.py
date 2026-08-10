import pandas as pd
import pytest

from quantportfolio.data.validation import validate_market_data


def test_valid_market_data_passes():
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

    validate_market_data(frame)


def test_negative_volume_fails():
    frame = pd.DataFrame(
        {
            "timestamp": ["2026-01-02T00:00:00+00:00"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [-1],
        }
    )

    with pytest.raises(ValueError, match="Volume cannot be negative"):
        validate_market_data(frame)


def test_invalid_high_fails():
    frame = pd.DataFrame(
        {
            "timestamp": ["2026-01-02T00:00:00+00:00"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [90.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        }
    )

    with pytest.raises(ValueError, match="High price"):
        validate_market_data(frame)


def test_invalid_timestamp_fails():
    frame = pd.DataFrame(
        {
            "timestamp": ["not-a-timestamp"],
            "symbol": ["TEST"],
            "open": [100.0],
            "high": [110.0],
            "low": [95.0],
            "close": [105.0],
            "volume": [1000],
        }
    )

    with pytest.raises(ValueError, match="invalid datetime"):
        validate_market_data(frame)


def test_duplicate_timestamp_symbol_fails():
    frame = pd.DataFrame(
        {
            "timestamp": [
                "2026-01-02T00:00:00+00:00",
                "2026-01-02T00:00:00+00:00",
            ],
            "symbol": ["TEST", "TEST"],
            "open": [100.0, 101.0],
            "high": [110.0, 111.0],
            "low": [95.0, 96.0],
            "close": [105.0, 106.0],
            "volume": [1000, 1100],
        }
    )

    with pytest.raises(ValueError, match="Duplicate"):
        validate_market_data(frame)