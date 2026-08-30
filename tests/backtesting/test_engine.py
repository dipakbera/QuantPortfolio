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

    result = run_backtest(
        return_data,
        config,
        strategy,
    )

    expected_returns = pd.Series(
        [
            0.014,
            0.015976331360946745,
            0.04,
            0.0325,
        ],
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

    expected_weights = pd.DataFrame(
        {
            "AAPL": [0.60, 0.25],
            "MSFT": [0.40, 0.75],
        },
        index=pd.DatetimeIndex(
            [
                timestamps[2],
                timestamps[4],
            ],
            name="timestamp",
        ),
    )

    pd.testing.assert_series_equal(
        result.portfolio_returns,
        expected_returns,
    )

    pd.testing.assert_frame_equal(
        result.portfolio_weights,
        expected_weights,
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


def test_run_backtest_applies_initial_transaction_cost_before_returns():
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
                    timestamps[0],
                    timestamps[0],
                    timestamps[1],
                    timestamps[1],
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                    timestamps[3],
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
                    0.01,
                    0.02,
                    0.01,
                    0.02,
                    0.10,
                    0.10,
                    0.05,
                    0.05,
                ],
            }
        )
    )

    config = BacktestConfig(
        initial_capital=1_000.0,
        lookback_observations=2,
        rebalance_interval=2,
        transaction_cost_rate=0.001,
    )

    def strategy(
        estimation_data: ReturnData,
        window: RebalanceWindow,
    ) -> PortfolioWeights:
        return PortfolioWeights(
            weights=pd.Series(
                [0.50, 0.50],
                index=["AAPL", "MSFT"],
                dtype=float,
            )
        )

    result = run_backtest(
        return_data,
        config,
        strategy,
    )

    expected_returns = pd.Series(
        [0.10, 0.05],
        index=pd.DatetimeIndex(
            [
                timestamps[2],
                timestamps[3],
            ],
            name="timestamp",
        ),
        name="portfolio_return",
    )

    expected_value = pd.Series(
        [
            999.0 * 1.10,
            999.0 * 1.10 * 1.05,
        ],
        index=expected_returns.index,
        name="portfolio_value",
    )

    expected_turnover = pd.Series(
        [1.0],
        index=pd.DatetimeIndex(
            [timestamps[2]],
            name="timestamp",
        ),
        name="turnover",
    )

    expected_transaction_costs = pd.Series(
        [0.001],
        index=expected_turnover.index,
        name="transaction_cost",
    )

    expected_weights = pd.DataFrame(
        {
            "AAPL": [0.50],
            "MSFT": [0.50],
        },
        index=pd.DatetimeIndex(
            [timestamps[2]],
            name="timestamp",
        ),
    )

    pd.testing.assert_series_equal(
        result.portfolio_returns,
        expected_returns,
    )

    pd.testing.assert_series_equal(
        result.portfolio_value,
        expected_value,
    )

    pd.testing.assert_series_equal(
        result.turnover,
        expected_turnover,
    )

    pd.testing.assert_series_equal(
        result.transaction_costs,
        expected_transaction_costs,
    )

    pd.testing.assert_frame_equal(
        result.portfolio_weights,
        expected_weights,
    )

def test_run_backtest_returns_net_portfolio_returns():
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
                    timestamps[0],
                    timestamps[0],
                    timestamps[1],
                    timestamps[1],
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                    timestamps[3],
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
                    0.01,
                    0.01,
                    0.02,
                    0.02,
                    0.10,
                    0.10,
                    0.05,
                    0.05,
                ],
            }
        )
    )

    config = BacktestConfig(
        initial_capital=1_000.0,
        lookback_observations=2,
        rebalance_interval=2,
        transaction_cost_rate=0.001,
    )

    def strategy(
        estimation_data: ReturnData,
        window: RebalanceWindow,
    ) -> PortfolioWeights:
        return PortfolioWeights(
            weights=pd.Series(
                [0.50, 0.50],
                index=["AAPL", "MSFT"],
                dtype=float,
            )
        )

    result = run_backtest(
        return_data=return_data,
        config=config,
        strategy=strategy,
    )

    expected = pd.Series(
        [
            (1.0 - 0.001)
            * (1.0 + 0.10)
            - 1.0,
            0.05,
        ],
        index=pd.DatetimeIndex(
            [
                timestamps[2],
                timestamps[3],
            ],
            name="timestamp",
        ),
        name="net_portfolio_return",
        dtype=float,
    )

    pd.testing.assert_series_equal(
        result.net_portfolio_returns,
        expected,
    )


def test_net_portfolio_returns_compound_to_portfolio_value():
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
                    timestamps[0],
                    timestamps[0],
                    timestamps[1],
                    timestamps[1],
                    timestamps[2],
                    timestamps[2],
                    timestamps[3],
                    timestamps[3],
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
                    0.01,
                    0.01,
                    0.02,
                    0.02,
                    0.10,
                    0.10,
                    0.05,
                    0.05,
                ],
            }
        )
    )

    config = BacktestConfig(
        initial_capital=1_000.0,
        lookback_observations=2,
        rebalance_interval=2,
        transaction_cost_rate=0.001,
    )

    def strategy(
        estimation_data: ReturnData,
        window: RebalanceWindow,
    ) -> PortfolioWeights:
        return PortfolioWeights(
            weights=pd.Series(
                [0.50, 0.50],
                index=["AAPL", "MSFT"],
                dtype=float,
            )
        )

    result = run_backtest(
        return_data=return_data,
        config=config,
        strategy=strategy,
    )

    value_from_net_returns = (
        config.initial_capital
        * (
            1.0
            + result.net_portfolio_returns
        ).cumprod()
    )

    value_from_net_returns.name = (
        "portfolio_value"
    )

    pd.testing.assert_series_equal(
        value_from_net_returns,
        result.portfolio_value,
    )