from datetime import (
    datetime,
    timedelta,
)

import pandas as pd

from fastapi.testclient import (
    TestClient,
)

from quantportfolio.api.app import (
    create_app,
)
from quantportfolio.api.dependencies import (
    get_data_source,
)
from quantportfolio.data.models import (
    MarketData,
)


class FakeSignalDataSource:
    def __init__(self):
        self.calls = []

    def get_daily_data(
        self,
        symbols,
        start,
        end,
    ):
        self.calls.append(tuple(symbols))

        symbol = symbols[0]

        timestamps = [
            datetime(2025, 1, 1)
            + timedelta(days=index)
            for index in range(80)
        ]

        if symbol == "INFY.NS":
            step = 0.8

        elif symbol == "^NSEI":
            step = 0.3

        else:
            raise ValueError(
                f"Unexpected symbol: {symbol}"
            )

        rows = []

        for index, timestamp in enumerate(
            timestamps
        ):
            price = 100.0 + index * step

            rows.append(
                {
                    "timestamp": timestamp,
                    "symbol": symbol,
                    "open": price,
                    "high": price + 1.0,
                    "low": price - 1.0,
                    "close": price,
                    "volume": 1_000_000,
                }
            )

        return MarketData(
            frame=pd.DataFrame(rows)
        )

def _build_client():
    app = create_app()

    data_source = FakeSignalDataSource()

    app.dependency_overrides[
        get_data_source
    ] = lambda: data_source

    return TestClient(app), data_source

def test_signal_analysis_endpoint_returns_current_signal_and_evidence():
    client, data_source = _build_client()

    response = client.post(
        "/signals/analyze",
        json={
            "symbol": "INFY.NS",
            "benchmark_symbol": "^NSEI",
            "start_date": "2025-01-01",
            "end_date": "2025-03-31",
            "trend_window": 20,
            "momentum_periods": 10,
            "volatility_recent_window": 10,
            "volatility_reference_window": 10,
            "relative_strength_periods": 10,
        },
    )

    assert response.status_code == 200
    assert data_source.calls == [
        ("INFY.NS",),
        ("^NSEI",),
    ]

    payload = response.json()

    assert payload["symbol"] == "INFY.NS"
    assert payload["benchmark_symbol"] == "^NSEI"

    assert payload["indication"] in {
        "accumulate",
        "hold",
        "reduce",
        "no_signal",
    }

    assert "trend" in payload
    assert "momentum" in payload
    assert "volatility" in payload
    assert "relative_strength" in payload

    assert "strategy_performance" in payload
    assert "buy_and_hold_performance" in payload


def test_signal_analysis_endpoint_rejects_same_asset_and_benchmark():
    client, _ = _build_client()

    response = client.post(
        "/signals/analyze",
        json={
            "symbol": "INFY.NS",
            "benchmark_symbol": "INFY.NS",
            "start_date": "2025-01-01",
            "end_date": "2025-03-31",
        },
    )

    assert response.status_code == 400