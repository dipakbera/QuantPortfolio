import pandas as pd

from quantportfolio.data.models import OHLCV_COLUMNS


def validate_market_data(frame: pd.DataFrame) -> None:
    """
    Validate the structural and numerical integrity of OHLCV market data.

    Raises:
        ValueError: If the market data violates the canonical schema
                    or financial consistency rules.
    """
    missing_columns = set(OHLCV_COLUMNS) - set(frame.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if frame["timestamp"].isna().any():
        raise ValueError("Timestamp cannot be missing.")

    timestamps = pd.to_datetime(frame["timestamp"], errors="coerce")

    if timestamps.isna().any():
        raise ValueError("Timestamp contains invalid datetime values.")

    if frame[["timestamp", "symbol"]].duplicated().any():
        raise ValueError(
            "Duplicate (timestamp, symbol) observations are not allowed."
        )

    ohlcv_columns = [
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]

    if frame[ohlcv_columns].isna().any().any():
        raise ValueError(
            "Market data contains missing OHLCV values."
        )

    for column in ohlcv_columns:
        if not pd.api.types.is_numeric_dtype(frame[column]):
            raise ValueError(
                f"Column '{column}' must contain numeric values."
            )

    price_columns = ("open", "high", "low", "close")

    for column in price_columns:
        if (frame[column] <= 0).any():
            raise ValueError(
                f"Column '{column}' contains non-positive prices."
            )

    if (frame["volume"] < 0).any():
        raise ValueError("Volume cannot be negative.")

    if (
        frame["high"]
        < frame[["open", "close", "low"]].max(axis=1)
    ).any():
        raise ValueError(
            "High price must be greater than or equal to all OHLC prices."
        )

    if (
        frame["low"]
        > frame[["open", "close", "high"]].min(axis=1)
    ).any():
        raise ValueError(
            "Low price must be less than or equal to all OHLC prices."
        )