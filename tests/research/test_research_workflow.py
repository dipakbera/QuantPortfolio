from datetime import datetime

import pandas as pd
import pytest

from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.data.models import (
    MarketData,
)
from quantportfolio.research.models import (
    ResearchReport,
)
from quantportfolio.research.workflow import (
    run_research_workflow,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)


class FakeDataSource:
    """
    Deterministic in-memory data source for workflow tests.
    """

    def __init__(self) -> None:
        self.calls: list[
            tuple[
                list[str],
                datetime,
                datetime,
            ]
        ] = []

    def get_daily_data(
        self,
        symbols,
        start,
        end,
    ) -> MarketData:
        self.calls.append(
            (
                list(symbols),
                start,
                end,
            )
        )

        timestamps = pd.date_range(
            "2024-01-01",
            periods=12,
            freq="B",
            tz="UTC",
        )

        prices = {
            "AAPL": [
                100.0,
                102.0,
                101.0,
                103.0,
                102.0,
                98.0,
                104.0,
                99.0,
                105.0,
                100.0,
                106.0,
                101.0,
            ],
            "MSFT": [
                200.0,
                203.0,
                201.0,
                204.0,
                202.0,
                194.0,
                205.0,
                196.0,
                207.0,
                198.0,
                209.0,
                200.0,
            ],
            "^GSPC": [
                4000.0,
                4020.0,
                3990.0,
                4040.0,
                4000.0,
                3960.0,
                4050.0,
                3980.0,
                4070.0,
                4010.0,
                4090.0,
                4030.0,
            ],
        }

        rows = []

        for symbol in symbols:
            for timestamp, close in zip(
                timestamps,
                prices[symbol],
            ):
                rows.append(
                    {
                        "timestamp": timestamp,
                        "symbol": symbol,
                        "open": close,
                        "high": close,
                        "low": close,
                        "close": close,
                        "volume": 1_000.0,
                    }
                )

        return MarketData(
            frame=pd.DataFrame(rows)
        )


def _build_config() -> BacktestConfig:
    return BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=5,
        rebalance_interval=2,
        transaction_cost_rate=0.001,
    )


def _start() -> datetime:
    return datetime(
        2024,
        1,
        1,
    )


def _end() -> datetime:
    return datetime(
        2024,
        2,
        1,
    )


def test_run_research_workflow_returns_research_report():
    result = run_research_workflow(
        data_source=FakeDataSource(),
        symbols=[
            "AAPL",
            "MSFT",
        ],
        start=_start(),
        end=_end(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    assert isinstance(
        result,
        ResearchReport,
    )


def test_run_research_workflow_evaluates_risk_decomposition():
    result = run_research_workflow(
        data_source=FakeDataSource(),
        symbols=[
            "AAPL",
            "MSFT",
        ],
        start=_start(),
        end=_end(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    assert (
        result.research
        .risk_decomposition
        is not None
    )


def test_run_research_workflow_has_no_benchmark_when_not_requested():
    result = run_research_workflow(
        data_source=FakeDataSource(),
        symbols=[
            "AAPL",
            "MSFT",
        ],
        start=_start(),
        end=_end(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    assert result.benchmark is None


def test_run_research_workflow_loads_portfolio_data():
    data_source = FakeDataSource()

    run_research_workflow(
        data_source=data_source,
        symbols=[
            "AAPL",
            "MSFT",
        ],
        start=_start(),
        end=_end(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    assert data_source.calls == [
        (
            [
                "AAPL",
                "MSFT",
            ],
            _start(),
            _end(),
        )
    ]


def test_run_research_workflow_adds_benchmark_when_requested():
    data_source = FakeDataSource()

    result = run_research_workflow(
        data_source=data_source,
        symbols=[
            "AAPL",
            "MSFT",
        ],
        start=_start(),
        end=_end(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
        benchmark_symbol="^GSPC",
    )

    assert result.benchmark is not None

    assert data_source.calls == [
        (
            [
                "AAPL",
                "MSFT",
            ],
            _start(),
            _end(),
        ),
        (
            [
                "^GSPC",
            ],
            _start(),
            _end(),
        ),
    ]

def test_run_research_workflow_rejects_empty_symbols():
    with pytest.raises(
        ValueError,
        match="at least one symbol",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[],
            start=_start(),
            end=_end(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )


def test_run_research_workflow_rejects_blank_symbol():
    with pytest.raises(
        ValueError,
        match="non-empty strings",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "   ",
            ],
            start=_start(),
            end=_end(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )


def test_run_research_workflow_rejects_duplicate_symbols():
    with pytest.raises(
        ValueError,
        match="duplicate",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "AAPL",
            ],
            start=_start(),
            end=_end(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )


def test_run_research_workflow_rejects_invalid_date_order():
    with pytest.raises(
        ValueError,
        match="earlier than end",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "MSFT",
            ],
            start=_end(),
            end=_start(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )


def test_run_research_workflow_rejects_invalid_data_source():
    with pytest.raises(
        ValueError,
        match="get_daily_data",
    ):
        run_research_workflow(
            data_source=object(),
            symbols=[
                "AAPL",
                "MSFT",
            ],
            start=_start(),
            end=_end(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )


def test_run_research_workflow_rejects_non_callable_strategy():
    with pytest.raises(
        ValueError,
        match="Strategy must be callable",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "MSFT",
            ],
            start=_start(),
            end=_end(),
            config=_build_config(),
            strategy=object(),
        )


def test_run_research_workflow_rejects_blank_benchmark_symbol():
    with pytest.raises(
        ValueError,
        match="Benchmark symbol",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "MSFT",
            ],
            start=_start(),
            end=_end(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
            benchmark_symbol="   ",
        )

def test_run_research_workflow_rejects_invalid_start_type():
    with pytest.raises(
        ValueError,
        match="Start must be a datetime",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "MSFT",
            ],
            start="2024-01-01",
            end=_end(),
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )


def test_run_research_workflow_rejects_invalid_end_type():
    with pytest.raises(
        ValueError,
        match="End must be a datetime",
    ):
        run_research_workflow(
            data_source=FakeDataSource(),
            symbols=[
                "AAPL",
                "MSFT",
            ],
            start=_start(),
            end="2024-02-01",
            config=_build_config(),
            strategy=EqualWeightStrategy(),
        )