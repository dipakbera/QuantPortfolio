from datetime import (
    date,
    datetime,
)

from quantportfolio.api.comparison import (
    execute_strategy_comparison,
)
from quantportfolio.api.models import (
    StrategyComparisonRequest,
)
from quantportfolio.data.models import (
    MarketData,
)

import pandas as pd


class FakeDataSource:
    def get_daily_data(
        self,
        symbols,
        start,
        end,
    ) -> MarketData:
        timestamps = pd.date_range(
            "2024-01-01",
            periods=100,
            freq="B",
            tz="UTC",
        )

        rows = []

        for symbol_index, symbol in enumerate(
            symbols
        ):
            base = (
                100.0
                + symbol_index * 20.0
            )

            for index, timestamp in enumerate(
                timestamps
            ):
                price = (
                    base
                    + index * 0.2
                    + (index % 7) * 0.1
                )

                rows.append(
                    {
                        "timestamp": (
                            timestamp
                        ),
                        "symbol": symbol,
                        "open": price,
                        "high": (
                            price + 1.0
                        ),
                        "low": (
                            price - 1.0
                        ),
                        "close": price,
                        "volume": (
                            1_000_000
                            + index
                        ),
                    }
                )

        return MarketData(
            pd.DataFrame(
                rows
            )
        )


def test_execute_strategy_comparison_returns_requested_strategies():
    request = (
        StrategyComparisonRequest(
            symbols=[
                "AAA",
                "BBB",
            ],
            start_date=date(
                2024,
                1,
                1,
            ),
            end_date=date(
                2024,
                12,
                31,
            ),
            strategies=[
                "equal_weight",
                "minimum_variance",
            ],
            lookback_observations=20,
            rebalance_interval=10,
        )
    )

    result = (
        execute_strategy_comparison(
            request=request,
            data_source=FakeDataSource(),
        )
    )

    assert [
        item.strategy
        for item in result.results
    ] == [
        "equal_weight",
        "minimum_variance",
    ]


def test_execute_strategy_comparison_returns_portfolio_values():
    request = (
        StrategyComparisonRequest(
            symbols=[
                "AAA",
                "BBB",
            ],
            start_date=date(
                2024,
                1,
                1,
            ),
            end_date=date(
                2024,
                12,
                31,
            ),
            strategies=[
                "equal_weight",
            ],
            lookback_observations=20,
            rebalance_interval=10,
        )
    )

    result = (
        execute_strategy_comparison(
            request=request,
            data_source=FakeDataSource(),
        )
    )

    item = result.results[0]

    assert (
        item.final_portfolio_value
        > 0
    )

    assert (
        len(item.portfolio_value)
        > 0
    )


def test_execute_strategy_comparison_preserves_strategy_order():
    request = (
        StrategyComparisonRequest(
            symbols=[
                "AAA",
                "BBB",
            ],
            start_date=date(
                2024,
                1,
                1,
            ),
            end_date=date(
                2024,
                12,
                31,
            ),
            strategies=[
                "maximum_sharpe",
                "equal_weight",
                "minimum_variance",
            ],
            lookback_observations=20,
            rebalance_interval=10,
        )
    )

    result = (
        execute_strategy_comparison(
            request=request,
            data_source=FakeDataSource(),
        )
    )

    assert [
        item.strategy
        for item in result.results
    ] == [
        "maximum_sharpe",
        "equal_weight",
        "minimum_variance",
    ]

class CountingFakeDataSource(
    FakeDataSource
):
    def __init__(self):
        self.calls = []

    def get_daily_data(
        self,
        symbols,
        start,
        end,
    ):
        self.calls.append(
            tuple(symbols)
        )

        return super().get_daily_data(
            symbols=symbols,
            start=start,
            end=end,
        )

def test_strategy_comparison_reuses_market_data_across_strategies():
    source = (
        CountingFakeDataSource()
    )

    request = (
        StrategyComparisonRequest(
            symbols=[
                "AAA",
                "BBB",
            ],
            start_date=date(
                2024,
                1,
                1,
            ),
            end_date=date(
                2024,
                12,
                31,
            ),
            strategies=[
                "equal_weight",
                "minimum_variance",
                "maximum_sharpe",
            ],
            lookback_observations=20,
            rebalance_interval=10,
        )
    )

    execute_strategy_comparison(
        request=request,
        data_source=source,
    )

    assert source.calls == [
        (
            "AAA",
            "BBB",
        )
    ]