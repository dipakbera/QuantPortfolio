import pandas as pd
import pytest

from quantportfolio.backtesting.models import BacktestConfig
from quantportfolio.backtesting.schedule import (
    build_rebalance_schedule,
)
from quantportfolio.backtesting.validation import (
    validate_backtest_config,
)


def test_valid_backtest_config_passes():
    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=3,
        rebalance_interval=2,
        transaction_cost_rate=0.001,
    )

    validate_backtest_config(config)


def test_backtest_config_rejects_non_positive_initial_capital():
    config = BacktestConfig(
        initial_capital=0.0,
        lookback_observations=3,
        rebalance_interval=2,
    )

    with pytest.raises(ValueError, match="Initial capital"):
        validate_backtest_config(config)


def test_backtest_config_rejects_invalid_lookback():
    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=0,
        rebalance_interval=2,
    )

    with pytest.raises(ValueError, match="Lookback observations"):
        validate_backtest_config(config)


def test_rebalance_schedule_builds_rolling_windows():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=10,
        freq="B",
    )
    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=3,
        rebalance_interval=2,
    )

    windows = build_rebalance_schedule(timestamps, config)

    assert len(windows) == 4

    assert windows[0].estimation_start == timestamps[0]
    assert windows[0].estimation_end == timestamps[2]
    assert windows[0].rebalance_timestamp == timestamps[3]
    assert windows[0].holding_start == timestamps[3]
    assert windows[0].holding_end == timestamps[4]

    assert windows[-1].estimation_start == timestamps[6]
    assert windows[-1].estimation_end == timestamps[8]
    assert windows[-1].holding_start == timestamps[9]
    assert windows[-1].holding_end == timestamps[9]


def test_rebalance_schedule_prevents_look_ahead_bias():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=10,
        freq="B",
    )
    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=3,
        rebalance_interval=2,
    )

    windows = build_rebalance_schedule(timestamps, config)

    for window in windows:
        assert window.estimation_end < window.rebalance_timestamp
        assert window.estimation_end < window.holding_start


def test_rebalance_schedule_rejects_unsorted_timestamps():
    timestamps = pd.DatetimeIndex(
        [
            pd.Timestamp("2024-01-02"),
            pd.Timestamp("2024-01-01"),
            pd.Timestamp("2024-01-03"),
            pd.Timestamp("2024-01-04"),
        ]
    )
    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=2,
        rebalance_interval=1,
    )

    with pytest.raises(ValueError, match="sorted"):
        build_rebalance_schedule(timestamps, config)


def test_rebalance_schedule_rejects_insufficient_history():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
    )
    config = BacktestConfig(
        initial_capital=1_000_000.0,
        lookback_observations=3,
        rebalance_interval=1,
    )

    with pytest.raises(ValueError, match="more timestamps"):
        build_rebalance_schedule(timestamps, config)