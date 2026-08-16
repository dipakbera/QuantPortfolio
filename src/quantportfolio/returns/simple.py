import pandas as pd

from quantportfolio.data.models import MarketData
from quantportfolio.returns.models import ReturnData


def calculate_simple_returns(
    market_data: MarketData,
) -> ReturnData:
    """
    Calculate simple close-to-close returns for each symbol.

    The input MarketData is not modified.

    Market data must be chronologically ordered within each symbol.
    """
    result = market_data.frame.copy()

    timestamps = result.groupby("symbol")["timestamp"]


    if not timestamps.apply(
        lambda series: series.is_monotonic_increasing
    ).all():
        raise ValueError(
            "Market data must be chronologically ordered by symbol."
        )

    result["return"] = (
        result.groupby("symbol")["close"]
        .pct_change()
    )

    return ReturnData(frame=result)