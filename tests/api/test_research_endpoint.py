from datetime import datetime

import pandas as pd
import pytest

from httpx2 import (
    ASGITransport,
    AsyncClient,
)

from quantportfolio.api.app import app
from quantportfolio.api.dependencies import (
    get_data_source,
)
from quantportfolio.data.models import (
    MarketData,
)


class FakeDataSource:
    def get_daily_data(
        self,
        symbols,
        start: datetime,
        end: datetime,
    ) -> MarketData:
        timestamps = pd.date_range(
            "2024-01-01",
            periods=80,
            freq="B",
            tz="UTC",
        )

        price_paths = {
            "RELIANCE.NS": [
                100.0 + ((i % 7) - 3) * 0.8 + i * 0.15
                for i in range(len(timestamps))
            ],
            "TCS.NS": [
                200.0 + ((i % 5) - 2) * 1.1 + i * 0.10
                for i in range(len(timestamps))
            ],
            "^NSEI": [
                1000.0 + ((i % 6) - 3) * 2.0 + i * 0.8
                for i in range(len(timestamps))
            ],
        }

        rows = []

        for symbol in symbols:
            prices = price_paths[symbol]

            for timestamp, close in zip(
                timestamps,
                prices,
            ):
                rows.append(
                    {
                        "timestamp": timestamp,
                        "symbol": symbol,
                        "open": close,
                        "high": close,
                        "low": close,
                        "close": close,
                        "volume": 1000.0,
                    }
                )

        return MarketData(
            frame=pd.DataFrame(rows)
        )


def _override_data_source():
    return FakeDataSource()


def setup_module():
    app.dependency_overrides[
        get_data_source
    ] = _override_data_source


def teardown_module():
    app.dependency_overrides.clear()


def _build_transport() -> ASGITransport:
    return ASGITransport(
        app=app,
    )


@pytest.mark.anyio
async def test_run_research_endpoint_returns_structured_response():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "initial_capital": 100000.0,
                "lookback_observations": 20,
                "rebalance_interval": 10,
                "transaction_cost_rate": 0.001,
                "benchmark_symbol": "^NSEI",
                "observations_per_year": 252,
                "confidence_level": 0.95,
            },
        )

    assert response.status_code == 200

    payload = response.json()

    assert "performance" in payload
    assert "trading" in payload
    assert "risk_decomposition" in payload
    assert "benchmark" in payload
    assert "final_portfolio_value" in payload

    assert payload[
        "final_portfolio_value"
    ] > 0


@pytest.mark.anyio
async def test_run_research_endpoint_returns_performance_metrics():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 20,
                "rebalance_interval": 10,
                "benchmark_symbol": "^NSEI",
            },
        )

    assert response.status_code == 200

    performance = (
        response.json()[
            "performance"
        ]
    )

    expected_metrics = {
        "total_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "downside_deviation",
        "sortino_ratio",
        "calmar_ratio",
        "historical_var",
        "historical_cvar",
        "maximum_drawdown",
        "maximum_drawdown_duration",
    }

    assert expected_metrics.issubset(
        performance.keys()
    )


@pytest.mark.anyio
async def test_run_research_endpoint_returns_risk_decomposition():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 20,
                "rebalance_interval": 10,
            },
        )

    assert response.status_code == 200

    risk = response.json()[
        "risk_decomposition"
    ]

    assert risk is not None

    symbols = {
        row["symbol"]
        for row in risk
    }

    assert symbols == {
        "RELIANCE.NS",
        "TCS.NS",
    }


@pytest.mark.anyio
async def test_run_research_endpoint_rejects_unknown_strategy():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "unknown_strategy",
                "lookback_observations": 20,
                "rebalance_interval": 10,
            },
        )

    assert response.status_code == 400

    assert "Unsupported strategy" in (
        response.json()["detail"]
    )


@pytest.mark.anyio
async def test_run_research_endpoint_rejects_invalid_request():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 0,
            },
        )

    assert response.status_code == 422

@pytest.mark.anyio
async def test_run_research_endpoint_returns_portfolio_timeseries():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 20,
                "rebalance_interval": 10,
                "transaction_cost_rate": 0.001,
            },
        )

    assert response.status_code == 200

    payload = response.json()

    assert (
        len(
            payload[
                "portfolio_value"
            ]
        )
        > 0
    )

    assert (
        len(
            payload[
                "net_portfolio_returns"
            ]
        )
        > 0
    )

    assert (
        len(
            payload[
                "portfolio_weights"
            ]
        )
        > 0
    )


@pytest.mark.anyio
async def test_run_research_endpoint_serializes_timeseries_points():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 20,
                "rebalance_interval": 10,
            },
        )

    assert response.status_code == 200

    payload = response.json()

    value_point = (
        payload[
            "portfolio_value"
        ][0]
    )

    assert "timestamp" in value_point
    assert "value" in value_point

    return_point = (
        payload[
            "net_portfolio_returns"
        ][0]
    )

    assert "timestamp" in return_point
    assert "value" in return_point

    weight_point = (
        payload[
            "portfolio_weights"
        ][0]
    )

    assert "timestamp" in weight_point
    assert "weights" in weight_point

    assert set(
        weight_point["weights"]
    ) == {
        "RELIANCE.NS",
        "TCS.NS",
    }

    assert "portfolio_value" in payload
    assert "net_portfolio_returns" in payload
    assert "portfolio_weights" in payload

@pytest.mark.anyio
async def test_run_research_endpoint_returns_benchmark_timeseries():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 20,
                "rebalance_interval": 10,
                "benchmark_symbol": "^NSEI",
            },
        )

    assert response.status_code == 200

    payload = response.json()

    benchmark_returns = (
        payload[
            "benchmark_returns"
        ]
    )

    assert benchmark_returns is not None
    assert len(benchmark_returns) > 0

    first_point = (
        benchmark_returns[0]
    )

    assert "timestamp" in first_point
    assert "value" in first_point

@pytest.mark.anyio
async def test_run_research_endpoint_has_no_benchmark_timeseries_without_benchmark():
    async with AsyncClient(
        transport=_build_transport(),
        base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/run",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategy": "equal_weight",
                "lookback_observations": 20,
                "rebalance_interval": 10,
            },
        )

    assert response.status_code == 200

    assert (
        response.json()[
            "benchmark_returns"
        ]
        is None
    )

@pytest.mark.anyio
async def test_compare_research_strategies_returns_multiple_results():
    async with AsyncClient(
            transport=_build_transport(),
            base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/compare",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategies": [
                    "equal_weight",
                    "minimum_variance",
                ],
                "lookback_observations": 20,
                "rebalance_interval": 10,
            },
        )

    assert response.status_code == 200

    payload = response.json()

    assert "results" in payload

    assert [
               item["strategy"]
               for item in payload["results"]
           ] == [
               "equal_weight",
               "minimum_variance",
           ]

@pytest.mark.anyio
async def test_compare_research_strategies_returns_growth_timeseries():
    async with AsyncClient(
            transport=_build_transport(),
            base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/compare",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategies": [
                    "equal_weight",
                ],
                "lookback_observations": 20,
                "rebalance_interval": 10,
            },
        )

    assert response.status_code == 200

    item = response.json()[
        "results"
    ][0]

    assert (
            len(item["portfolio_value"])
            > 0
    )

    first_point = (
        item["portfolio_value"][0]
    )

    assert "timestamp" in first_point
    assert "value" in first_point

@pytest.mark.anyio
async def test_compare_research_strategies_rejects_unknown_strategy():
    async with AsyncClient(
            transport=_build_transport(),
            base_url="http://testserver",
    ) as client:
        response = await client.post(
            "/research/compare",
            json={
                "symbols": [
                    "RELIANCE.NS",
                    "TCS.NS",
                ],
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "strategies": [
                    "unsupported_strategy",
                ],
            },
        )

    assert response.status_code == 422