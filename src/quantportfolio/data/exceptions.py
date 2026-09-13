class DataSourceError(Exception):
    """Base exception for market-data provider failures."""


class DataSourceUnavailableError(DataSourceError):
    """Raised when a market-data provider cannot complete a request."""


class SymbolDataUnavailableError(DataSourceError):
    """Raised when requested symbols do not have usable market data."""

    def __init__(
        self,
        symbols: list[str],
    ) -> None:
        self.symbols = list(symbols)

        joined_symbols = ", ".join(
            self.symbols
        )

        super().__init__(
            "Market data is unavailable for "
            f"the following symbol(s): "
            f"{joined_symbols}."
        )