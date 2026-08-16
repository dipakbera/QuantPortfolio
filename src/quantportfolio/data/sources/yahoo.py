from datetime import datetime
from typing import Sequence

import pandas as pd
import yfinance as yf

from quantportfolio.data.models import MarketData
from quantportfolio.data.pipeline import prepare_market_data


class YahooDataSource:
    """
    Yahoo Finance implementation of the QuantPortfolio DataSource contract.
    """

    def get_daily_data(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
    ) -> MarketData:
        """
        Download daily market data from Yahoo Finance and convert it
        into QuantPortfolio's canonical MarketData representation.
        """
        data = yf.download(
            tickers=list(symbols),
            start=start,
            end=end,
            interval="1d",
            auto_adjust=False,
            progress=False,
        )

        canonical = self._to_canonical_format(
            data,
            requested_symbols=symbols,
        )

        return prepare_market_data(canonical)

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
            raise ValueError("Yahoo Finance returned no market data.")

        if not isinstance(data.columns, pd.MultiIndex):
            raise ValueError(
                "Expected yfinance to return a MultiIndex column structure."
            )

        tickers = data.columns.get_level_values("Ticker").unique()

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
                missing_symbols.append(symbol)
                continue

            symbol_data = data.xs(
                symbol,
                level="Ticker",
                axis=1,
            )

            if not symbol_data[list(required_fields)].notna().any().any():
                missing_symbols.append(symbol)

        if missing_symbols:
            raise ValueError(
                "Yahoo Finance returned no usable market data for "
                f"requested symbols: {sorted(missing_symbols)}"
            )

        frames = []

        for symbol in tickers:
            symbol_data = data.xs(
                symbol,
                level="Ticker",
                axis=1,
            )

            canonical = symbol_data.reset_index()

            canonical = canonical.rename(
                columns={
                    "Date": "timestamp",
                    "Open": "open",
                    "High": "high",
                    "Low": "low",
                    "Close": "close",
                    "Volume": "volume",
                }
            )

            canonical["symbol"] = symbol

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

            frames.append(canonical)

        result = pd.concat(
            frames,
            ignore_index=True,
        )

        result.columns.name = None

        return result