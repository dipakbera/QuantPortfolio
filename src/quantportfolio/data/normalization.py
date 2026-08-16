import pandas as pd


def normalize_timestamps(frame: pd.DataFrame) -> pd.DataFrame:
    """
    Return a copy of market data with timestamps normalized to UTC.

    The original DataFrame is not modified.
    """
    normalized = frame.copy()

    normalized["timestamp"] = pd.to_datetime(
        normalized["timestamp"],
        utc=True,
    )

    return normalized

def sort_market_data(frame: pd.DataFrame) -> pd.DataFrame:
    """
    Return a copy of market data sorted by timestamp and symbol.

    The original DataFrame is not modified.
    """
    # return frame.sort_values(
    #     by=["timestamp", "symbol"],
    #     ascending=[True, True],
    # ).reset_index(drop=True)
    return frame.sort_values(
        by=["symbol", "timestamp"],
        ascending=[True, True],
    ).reset_index(drop=True)