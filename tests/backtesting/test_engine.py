import pandas as pd

from quantportfolio.backtesting.engine import (
    run_backtest,
)
from quantportfolio.backtesting.models import (
    BacktestConfig,
    RebalanceWindow,
)
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData


def test_run_backtest_executes_strategy_for_each_rebalance_window():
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
                    timestamps[1],
                    timestamps[1],
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                    timestamps[3],
                    timestamps[4],
                    timestamps[4],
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
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.10,
                    0.20,
                    0.10,
                    0.20,
                    0.01,
                    0.02,
                    0.02,
                    0.01,
                    0.04,
                    0.04,
                    0.04,
                    0.03,
                ],
            }
        )
    )

    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=2,
        rebalance_interval=2,
    )

    observed_windows: list[RebalanceWindow] = []
    observed_estimation_data: list[ReturnData] = []

    def strategy(
        estimation_data: ReturnData,
        window: RebalanceWindow,
    ) -> PortfolioWeights:
        observed_windows.append(window)
        observed_estimation_data.append(estimation_data)

        if window.rebalance_timestamp == timestamps[2]:
            return PortfolioWeights(
                weights=pd.Series(
                    [0.40, 0.60],
                    index=["MSFT", "AAPL"],
                    dtype=float,
                )
            )

        return PortfolioWeights(
            weights=pd.Series(
                [0.75, 0.25],
                index=["MSFT", "AAPL"],
                dtype=float,
            )
        )

    portfolio_returns = run_backtest(
        return_data,
        config,
        strategy,
    )

    expected_returns = pd.Series(
        [0.014, 0.016, 0.04, 0.0325],
        index=pd.DatetimeIndex(
            [
                timestamps[2],
                timestamps[3],
                timestamps[4],
                timestamps[5],
            ],
            name="timestamp",
        ),
        name="portfolio_return",
    )

    pd.testing.assert_series_equal(
        portfolio_returns,
        expected_returns,
    )

    assert len(observed_windows) == 2

    assert observed_windows[0].rebalance_timestamp == timestamps[2]
    assert observed_windows[1].rebalance_timestamp == timestamps[4]

    assert set(
        observed_estimation_data[0].frame["timestamp"]
    ) == {
        timestamps[0],
        timestamps[1],
    }

    assert set(
        observed_estimation_data[1].frame["timestamp"]
    ) == {
        timestamps[2],
        timestamps[3],
    }

    for estimation_data, window in zip(
        observed_estimation_data,
        observed_windows,
    ):
        assert (
            estimation_data.frame["timestamp"].max()
            < window.rebalance_timestamp
        )