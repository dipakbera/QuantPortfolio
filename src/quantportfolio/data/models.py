from dataclasses import dataclass

import pandas as pd


OHLCV_COLUMNS = (
    "timestamp",
    "symbol",
    "open",
    "high",
    "low",
    "close",
    "volume",
)


@dataclass(frozen=True)
class MarketData:
    """
    Canonical market data representation for QuantPortfolio.

    The underlying DataFrame contains OHLCV observations with
    timestamp and symbol identifying each observation.
    Validation is handled separately by the Data Layer.
    """

    frame: pd.DataFrame