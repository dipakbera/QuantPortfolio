import pandas as pd

from quantportfolio.data.models import MarketData
from quantportfolio.data.normalization import (
    normalize_timestamps,
    sort_market_data,
)
from quantportfolio.data.validation import validate_market_data


def prepare_market_data(frame: pd.DataFrame) -> MarketData:
    """
    Normalize, sort, validate, and wrap raw market data.

    The input DataFrame is not modified.
    """
    normalized = normalize_timestamps(frame)
    sorted_data = sort_market_data(normalized)

    validate_market_data(sorted_data)

    return MarketData(frame=sorted_data)