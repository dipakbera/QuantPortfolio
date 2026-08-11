from datetime import datetime
from typing import Protocol, Sequence

from quantportfolio.data.models import MarketData


class DataSource(Protocol):
    """
    Interface for market-data providers.

    Implementations must return canonical QuantPortfolio MarketData.
    """

    def get_daily_data(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
    ) -> MarketData:
        """
        Retrieve daily market data for the requested symbols and period.
        """
        ...