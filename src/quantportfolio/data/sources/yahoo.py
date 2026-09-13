from datetime import datetime
from typing import Sequence

import pandas as pd
import yfinance as yf

from quantportfolio.data.exceptions import (
    DataSourceUnavailableError,
    SymbolDataUnavailableError,
)
from quantportfolio.data.models import MarketData
from quantportfolio.data.pipeline import prepare_market_data


class YahooDataSource:
    """
    Yahoo Finance implementation of the QuantPortfolio DataSource contract.
    """

    def __init__(
        self,
        max_retries: int = 2,
    ) -> None:
        if max_retries < 0:
            raise ValueError(
                "max_retries must be non-negative."
            )

        self.max_retries = max_retries

    def _download(
            self,
            symbols: Sequence[str],
            start: datetime,
            end: datetime,
    ) -> pd.DataFrame:
        attempts = self.max_retries + 1

        last_error: Exception | None = None

        for _ in range(attempts):
            try:
                return yf.download(
                    tickers=list(symbols),
                    start=start,
                    end=end,
                    interval="1d",
                    auto_adjust=False,
                    progress=False,
                )
            except Exception as exc:
                last_error = exc

        raise DataSourceUnavailableError(
            "Yahoo Finance could not complete "
            "the market-data request after "
            f"{attempts} attempt(s)."
        ) from last_error

    def get_daily_data(
            self,
            symbols: Sequence[str],
            start: datetime,
            end: datetime,
    ) -> MarketData:
        data = self._download(
            symbols=symbols,
            start=start,
            end=end,
        )

        if data is None or data.empty:
            raise SymbolDataUnavailableError(
                list(symbols)
            )

        canonical = self._to_canonical_format(
            data,
            requested_symbols=symbols,
        )

        return prepare_market_data(
            canonical
        )

    @staticmethod
    def _to_canonical_format(
        data: pd.DataFrame,
        requested_symbols: Sequence[str],
    ) -> pd.DataFrame:
        """
        Convert yfinance MultiIndex output into the
        QuantPortfolio canonical OHLCV schema.
        """
        if data.empty:
            raise SymbolDataUnavailableError(
                list(requested_symbols)
            )

        if not isinstance(
            data.columns,
            pd.MultiIndex,
        ):
            raise ValueError(
                "Expected yfinance to return "
                "a MultiIndex column structure."
            )

        tickers = (
            data.columns
            .get_level_values(
                "Ticker"
            )
            .unique()
        )

        required_fields = {
            "Open",
            "High",
            "Low",
            "Close",
            "Volume",
        }

        missing_symbols = []

        for symbol in requested_symbols:
            if symbol not in tickers:
                missing_symbols.append(
                    symbol
                )
                continue

            symbol_data = data.xs(
                symbol,
                level="Ticker",
                axis=1,
            )

            if not (
                symbol_data[
                    list(
                        required_fields
                    )
                ]
                .notna()
                .any()
                .any()
            ):
                missing_symbols.append(
                    symbol
                )

        if missing_symbols:
            raise SymbolDataUnavailableError(
                sorted(
                    missing_symbols
                )
            )

        frames = []

        for symbol in tickers:
            symbol_data = data.xs(
                symbol,
                level="Ticker",
                axis=1,
            )

            canonical = (
                symbol_data
                .reset_index()
            )

            canonical = (
                canonical.rename(
                    columns={
                        "Date": (
                            "timestamp"
                        ),
                        "Open": "open",
                        "High": "high",
                        "Low": "low",
                        "Close": "close",
                        "Volume": "volume",
                    }
                )
            )

            canonical[
                "symbol"
            ] = symbol

            canonical = canonical[
                [
                    "timestamp",
                    "symbol",
                    "open",
                    "high",
                    "low",
                    "close",
                    "volume",
                ]
            ]

            frames.append(
                canonical
            )

        result = pd.concat(
            frames,
            ignore_index=True,
        )

        result.columns.name = None

        return result