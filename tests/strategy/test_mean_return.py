import pandas as pd
import pytest

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.mean_return import (
    MeanReturnStrategy,
)
from quantportfolio.strategy.models import StrategyConfig


def _build_window() -> RebalanceWindow:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    return RebalanceWindow(
        estimation_start=timestamps[0],
        estimation_end=timestamps[2],
        rebalance_timestamp=timestamps[3],
        holding_start=timestamps[3],
        holding_end=timestamps[3],
    )


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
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
                ],
                "symbol": [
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
                    0.03,
                    0.01,
                    0.02,
                    0.04,
                ],
            }
        )
    )


def test_mean_return_strategy_returns_portfolio_weights():
    strategy = MeanReturnStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert isinstance(
        result,
        PortfolioWeights,
    )


def test_mean_return_strategy_is_fully_invested():
    strategy = MeanReturnStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert result.weights.sum() == pytest.approx(1.0)


def test_mean_return_strategy_weights_are_proportional_to_positive_mean_returns():
    strategy = MeanReturnStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    # AAPL mean = (0.01 + 0.03 + 0.02) / 3
    # MSFT mean = (0.03 + 0.01 + 0.04) / 3
    #
    # Therefore:
    #
    # AAPL = 0.02 / 0.045
    # MSFT = 0.026666... / 0.045

    expected = pd.Series(
        [
            0.02 / (0.02 + (0.03 + 0.01 + 0.04) / 3),
            ((0.03 + 0.01 + 0.04) / 3)
            / (
                0.02
                + (0.03 + 0.01 + 0.04) / 3
            ),
        ],
        index=pd.Index(
            ["AAPL", "MSFT"],
        ),
        dtype=float,
    )

    pd.testing.assert_series_equal(
        result.weights,
        expected,
    )


def test_mean_return_strategy_uses_unique_sorted_symbols():
    strategy = MeanReturnStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert list(result.weights.index) == [
        "AAPL",
        "MSFT",
    ]


def test_mean_return_strategy_ignores_negative_mean_returns():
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
                    timestamps[2],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.10,
                    -0.05,
                    0.20,
                    -0.02,
                    0.15,
                    -0.03,
                ],
            }
        )
    )

    strategy = MeanReturnStrategy()

    result = strategy(
        return_data,
        _build_window(),
    )

    assert result.weights["AAPL"] == pytest.approx(1.0)
    assert result.weights["MSFT"] == pytest.approx(0.0)


def test_mean_return_strategy_falls_back_to_equal_weight_when_no_positive_returns():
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
                    timestamps[2],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    -0.01,
                    -0.02,
                    -0.03,
                    -0.01,
                    -0.02,
                    -0.04,
                ],
            }
        )
    )

    strategy = MeanReturnStrategy()

    result = strategy(
        return_data,
        _build_window(),
    )

    expected = pd.Series(
        [0.50, 0.50],
        index=pd.Index(
            ["AAPL", "MSFT"],
        ),
        dtype=float,
    )

    pd.testing.assert_series_equal(
        result.weights,
        expected,
    )


def test_mean_return_strategy_handles_zero_mean_returns():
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
                    timestamps[2],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.0,
                    0.01,
                    0.0,
                    0.03,
                    0.0,
                    0.02,
                ],
            }
        )
    )

    strategy = MeanReturnStrategy()

    result = strategy(
        return_data,
        _build_window(),
    )

    assert result.weights["AAPL"] == pytest.approx(
        0.0
    )

    assert result.weights["MSFT"] == pytest.approx(
        1.0
    )


def test_mean_return_strategy_respects_minimum_weight():
    config = StrategyConfig(
        min_weight=0.20,
        max_weight=1.0,
    )

    strategy = MeanReturnStrategy(
        config=config,
    )

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (result.weights >= 0.20).all()
    assert result.weights.sum() == pytest.approx(1.0)


def test_mean_return_strategy_respects_maximum_weight():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=0.60,
    )

    strategy = MeanReturnStrategy(
        config=config,
    )

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (result.weights <= 0.60).all()
    assert result.weights.sum() == pytest.approx(1.0)


def test_mean_return_strategy_accepts_custom_strategy_config():
    config = StrategyConfig(
        min_weight=0.10,
        max_weight=0.80,
        risk_free_rate=0.05,
    )

    strategy = MeanReturnStrategy(
        config=config,
    )

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert result.weights.sum() == pytest.approx(1.0)


def test_mean_return_strategy_rejects_empty_data():
    strategy = MeanReturnStrategy()

    empty_data = ReturnData(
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
            empty_data,
            _build_window(),
        )


def test_mean_return_strategy_rejects_missing_columns():
    strategy = MeanReturnStrategy()

    invalid_data = ReturnData(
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
            invalid_data,
            _build_window(),
        )


def test_mean_return_strategy_rejects_missing_symbols():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "symbol",
    ] = None

    strategy = MeanReturnStrategy()

    with pytest.raises(
        ValueError,
        match="missing symbols",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_mean_return_strategy_rejects_missing_returns():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = None

    strategy = MeanReturnStrategy()

    with pytest.raises(
        ValueError,
        match="missing returns",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_mean_return_strategy_rejects_non_numeric_returns():
    data = _build_return_data()

    data.frame["return"] = data.frame[
        "return"
    ].astype(str)

    strategy = MeanReturnStrategy()

    with pytest.raises(
        ValueError,
        match="Returns must be numeric",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_mean_return_strategy_rejects_infinite_returns():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = float("inf")

    strategy = MeanReturnStrategy()

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_mean_return_strategy_is_callable():
    strategy = MeanReturnStrategy()

    assert callable(strategy)

def test_mean_return_strategy_preserves_maximum_weight_after_projection():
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
                    timestamps[2],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.30,
                    0.01,
                    0.30,
                    0.01,
                    0.30,
                    0.01,
                ],
            }
        )
    )

    strategy = MeanReturnStrategy(
        config=StrategyConfig(
            min_weight=0.0,
            max_weight=0.60,
        )
    )

    result = strategy(
        return_data,
        _build_window(),
    )

    assert (
        result.weights <= 0.60 + 1e-8
    ).all()

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )

def test_mean_return_strategy_preserves_minimum_weight_after_projection():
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
                    timestamps[2],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.30,
                    0.01,
                    0.30,
                    0.01,
                    0.30,
                    0.01,
                ],
            }
        )
    )

    strategy = MeanReturnStrategy(
        config=StrategyConfig(
            min_weight=0.20,
            max_weight=1.0,
        )
    )

    result = strategy(
        return_data,
        _build_window(),
    )

    assert (
        result.weights >= 0.20 - 1e-8
    ).all()

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )