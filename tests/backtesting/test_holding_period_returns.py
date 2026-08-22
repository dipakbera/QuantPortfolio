import pandas as pd
import pytest

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.backtesting.returns import (
    calculate_holding_period_returns,
)
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData


def _window(timestamps: pd.DatetimeIndex) -> RebalanceWindow:
    return RebalanceWindow(
        estimation_start=timestamps[0],
        estimation_end=timestamps[1],
        rebalance_timestamp=timestamps[2],
        holding_start=timestamps[2],
        holding_end=timestamps[3],
    )


def _return_data(timestamps: pd.DatetimeIndex) -> ReturnData:
    return ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                    timestamps[3],
                ],
                "symbol": ["AAPL", "MSFT", "AAPL", "MSFT"],
                "return": [0.01, 0.02, -0.01, 0.03],
            }
        )
    )


def test_holding_period_returns_calculates_symbol_aligned_portfolio_returns():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
        tz="UTC",
    )
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["MSFT", "AAPL"],
            dtype=float,
        )
    )

    portfolio_returns = calculate_holding_period_returns(
        _return_data(timestamps),
        portfolio_weights,
        _window(timestamps),
    )

    expected_returns = pd.Series(
        [0.014, 0.006],
        index=pd.DatetimeIndex(
            [timestamps[2], timestamps[3]],
            name="timestamp",
        ),
        name="portfolio_return",
    )

    pd.testing.assert_series_equal(
        portfolio_returns,
        expected_returns,
    )


def test_holding_period_returns_uses_only_holding_window_dates():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=6,
        freq="B",
        tz="UTC",
    )
    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[0],
                    timestamps[0],
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                    timestamps[3],
                    timestamps[5],
                    timestamps[5],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.50,
                    0.50,
                    0.01,
                    0.02,
                    -0.01,
                    0.03,
                    0.50,
                    0.50,
                ],
            }
        )
    )
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    portfolio_returns = calculate_holding_period_returns(
        return_data,
        portfolio_weights,
        _window(timestamps),
    )

    assert portfolio_returns.index.tolist() == [
        timestamps[2],
        timestamps[3],
    ]


def test_holding_period_returns_rejects_missing_asset_return():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
        tz="UTC",
    )
    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                ],
                "symbol": ["AAPL", "MSFT", "AAPL"],
                "return": [0.01, 0.02, -0.01],
            }
        )
    )
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="missing portfolio asset returns",
    ):
        calculate_holding_period_returns(
            return_data,
            portfolio_weights,
            _window(timestamps),
        )


def test_holding_period_returns_rejects_missing_holding_period():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
        tz="UTC",
    )
    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [timestamps[0], timestamps[0]],
                "symbol": ["AAPL", "MSFT"],
                "return": [0.01, 0.02],
            }
        )
    )
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="does not contain the holding period",
    ):
        calculate_holding_period_returns(
            return_data,
            portfolio_weights,
            _window(timestamps),
        )