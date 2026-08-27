from datetime import datetime

import pandas as pd

from quantportfolio.data.sources.base import DataSource
from quantportfolio.returns.simple import (
    calculate_simple_returns,
)


def load_benchmark_returns(
    data_source: DataSource,
    symbol: str,
    start: datetime,
    end: datetime,
) -> pd.Series:
    """
    Load daily benchmark prices through a QuantPortfolio
    DataSource and convert them to a canonical return Series.

    The benchmark provider symbol is supplied by the caller.
    This keeps benchmark analytics independent of any specific
    market or data vendor.

    The first return observation is removed because a
    close-to-close return cannot be calculated without a
    preceding price observation.
    """

    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError(
            "Benchmark symbol must be a non-empty string."
        )

    if not isinstance(start, datetime):
        raise ValueError(
            "Start must be a datetime."
        )

    if not isinstance(end, datetime):
        raise ValueError(
            "End must be a datetime."
        )

    if start >= end:
        raise ValueError(
            "Start must be earlier than end."
        )

    if not hasattr(
        data_source,
        "get_daily_data",
    ) or not callable(
        data_source.get_daily_data
    ):
        raise ValueError(
            "Data source must implement get_daily_data."
        )

    market_data = data_source.get_daily_data(
        symbols=[symbol],
        start=start,
        end=end,
    )

    return_data = calculate_simple_returns(
        market_data
    )

    frame = return_data.frame.copy()

    returned_symbols = (
        frame["symbol"]
        .drop_duplicates()
        .tolist()
    )

    if returned_symbols != [symbol]:
        raise ValueError(
            "Benchmark data must contain exactly the "
            "requested symbol."
        )

    symbol_frame = (
        frame.loc[
            frame["symbol"] == symbol,
            [
                "timestamp",
                "return",
            ],
        ]
        .sort_values("timestamp")
        .reset_index(drop=True)
    )

    if symbol_frame.empty:
        raise ValueError(
            "Benchmark data does not contain observations."
        )

    if not pd.isna(
        symbol_frame.loc[0, "return"]
    ):
        raise ValueError(
            "Expected the first benchmark return "
            "observation to be undefined."
        )

    remaining_returns = (
        symbol_frame["return"].iloc[1:]
    )

    if remaining_returns.empty:
        raise ValueError(
            "Benchmark data must contain at least two "
            "price observations."
        )

    if remaining_returns.isna().any():
        raise ValueError(
            "Benchmark returns contain unexpected "
            "missing values."
        )

    benchmark_returns = pd.Series(
        remaining_returns.to_numpy(
            dtype=float
        ),
        index=pd.DatetimeIndex(
            symbol_frame[
                "timestamp"
            ].iloc[1:]
        ),
        name="benchmark_return",
        dtype=float,
    )

    benchmark_returns.index.name = None

    return benchmark_returns