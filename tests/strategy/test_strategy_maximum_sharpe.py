import pandas as pd
import pytest

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.maximum_sharpe import (
    MaximumSharpeStrategy,
)
from quantportfolio.strategy.models import StrategyConfig


def _build_window() -> RebalanceWindow:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=5,
        freq="B",
    )

    return RebalanceWindow(
        estimation_start=timestamps[0],
        estimation_end=timestamps[3],
        rebalance_timestamp=timestamps[4],
        holding_start=timestamps[4],
        holding_end=timestamps[4],
    )


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    return ReturnData(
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
                    0.03,
                    0.02,
                    0.01,
                    0.015,
                    0.025,
                    0.005,
                    0.015,
                ],
            }
        )
    )


def test_maximum_sharpe_strategy_returns_portfolio_weights():
    strategy = MaximumSharpeStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert isinstance(
        result,
        PortfolioWeights,
    )


def test_maximum_sharpe_strategy_is_fully_invested():
    strategy = MaximumSharpeStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )


def test_maximum_sharpe_strategy_uses_deterministic_symbol_order():
    strategy = MaximumSharpeStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert list(result.weights.index) == [
        "AAPL",
        "MSFT",
    ]


def test_maximum_sharpe_strategy_returns_non_negative_weights():
    strategy = MaximumSharpeStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (
        result.weights >= -1e-8
    ).all()


def test_maximum_sharpe_strategy_respects_maximum_weight():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=0.60,
    )

    strategy = MaximumSharpeStrategy(
        config=config,
    )

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (
        result.weights <= 0.60 + 1e-8
    ).all()

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )


def test_maximum_sharpe_strategy_respects_minimum_weight():
    config = StrategyConfig(
        min_weight=0.20,
        max_weight=1.0,
    )

    strategy = MaximumSharpeStrategy(
        config=config,
    )

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (
        result.weights >= 0.20 - 1e-8
    ).all()

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )


def test_maximum_sharpe_strategy_handles_single_asset():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": timestamps,
                "symbol": [
                    "AAPL",
                    "AAPL",
                    "AAPL",
                    "AAPL",
                ],
                "return": [
                    0.01,
                    0.02,
                    0.015,
                    0.005,
                ],
            }
        )
    )

    strategy = MaximumSharpeStrategy()

    result = strategy(
        return_data,
        _build_window(),
    )

    expected = pd.Series(
        [1.0],
        index=pd.Index(
            ["AAPL"],
        ),
        dtype=float,
    )

    pd.testing.assert_series_equal(
        result.weights,
        expected,
    )


def test_maximum_sharpe_strategy_rejects_empty_data():
    strategy = MaximumSharpeStrategy()

    return_data = ReturnData(
        frame=pd.DataFrame(
            columns=[
                "timestamp",
                "symbol",
                "return",
            ]
        )
    )

    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        strategy(
            return_data,
            _build_window(),
        )


def test_maximum_sharpe_strategy_rejects_missing_columns():
    strategy = MaximumSharpeStrategy()

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": pd.date_range(
                    "2024-01-01",
                    periods=2,
                ),
                "symbol": [
                    "AAPL",
                    "MSFT",
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        strategy(
            return_data,
            _build_window(),
        )


def test_maximum_sharpe_strategy_rejects_missing_returns():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = None

    strategy = MaximumSharpeStrategy()

    with pytest.raises(
        ValueError,
        match="missing returns",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_maximum_sharpe_strategy_rejects_infinite_returns():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = float("inf")

    strategy = MaximumSharpeStrategy()

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_maximum_sharpe_strategy_rejects_incomplete_return_matrix():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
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
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                ],
                "return": [
                    0.01,
                    0.02,
                    0.02,
                    0.01,
                    0.03,
                ],
            }
        )
    )

    strategy = MaximumSharpeStrategy()

    with pytest.raises(
        ValueError,
        match="Return matrix contains missing values",
    ):
        strategy(
            return_data,
            _build_window(),
        )


def test_maximum_sharpe_strategy_is_callable():
    strategy = MaximumSharpeStrategy()

    assert callable(strategy)