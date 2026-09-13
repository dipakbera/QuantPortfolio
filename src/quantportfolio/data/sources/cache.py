from copy import deepcopy
from datetime import datetime
from typing import Sequence

from quantportfolio.data.models import (
    MarketData,
)
from quantportfolio.data.sources.base import (
    DataSource,
)


class CachingDataSource:
    """
    Request-scoped in-memory cache around another DataSource.

    Identical market-data requests are delegated to the wrapped
    source only once for the lifetime of this object.
    """

    def __init__(
        self,
        source: DataSource,
    ) -> None:
        self._source = source

        self._cache: dict[
            tuple[
                tuple[str, ...],
                datetime,
                datetime,
            ],
            MarketData,
        ] = {}

    def get_daily_data(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
    ) -> MarketData:
        key = (
            tuple(symbols),
            start,
            end,
        )

        if key not in self._cache:
            self._cache[key] = (
                self._source.get_daily_data(
                    symbols=symbols,
                    start=start,
                    end=end,
                )
            )

        return deepcopy(
            self._cache[key]
        )