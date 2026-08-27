import pandas as pd
import pytest

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.minimum_variance import (
    MinimumVarianceStrategy,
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
    """
    Construct two assets with zero covariance and different
    variances.

    LOW:
        [0.01, -0.01, 0.01, -0.01]

    HIGH:
        [0.02, 0.02, -0.02, -0.02]

    Their sample covariance is zero.

    LOW variance  = 0.000133333...
    HIGH variance = 0.000533333...

    The unconstrained minimum-variance solution is therefore:

        LOW  = 0.80
        HIGH = 0.20
    """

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
                    "LOW",
                    "HIGH",
                    "LOW",
                    "HIGH",
                    "LOW",
                    "HIGH",
                    "LOW",
                    "HIGH",
                ],
                "return": [
                    0.01,
                    0.02,
                    -0.01,
                    0.02,
                    0.01,
                    -0.02,
                    -0.01,
                    -0.02,
                ],
            }
        )
    )


def test_minimum_variance_strategy_returns_portfolio_weights():
    strategy = MinimumVarianceStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert isinstance(
        result,
        PortfolioWeights,
    )


def test_minimum_variance_strategy_is_fully_invested():
    strategy = MinimumVarianceStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )


def test_minimum_variance_strategy_prefers_lower_variance_asset():
    strategy = MinimumVarianceStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (
        result.weights["LOW"]
        > result.weights["HIGH"]
    )


def test_minimum_variance_strategy_matches_known_two_asset_solution():
    strategy = MinimumVarianceStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert result.weights["LOW"] == pytest.approx(
        0.80,
        abs=1e-5,
    )

    assert result.weights["HIGH"] == pytest.approx(
        0.20,
        abs=1e-5,
    )


def test_minimum_variance_strategy_uses_deterministic_symbol_order():
    strategy = MinimumVarianceStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert list(result.weights.index) == [
        "HIGH",
        "LOW",
    ]


def test_minimum_variance_strategy_respects_maximum_weight():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=0.60,
    )

    strategy = MinimumVarianceStrategy(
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


def test_minimum_variance_strategy_respects_minimum_weight():
    config = StrategyConfig(
        min_weight=0.30,
        max_weight=1.0,
    )

    strategy = MinimumVarianceStrategy(
        config=config,
    )

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert (
        result.weights >= 0.30 - 1e-8
    ).all()

    assert result.weights.sum() == pytest.approx(
        1.0,
        abs=1e-8,
    )


def test_minimum_variance_strategy_handles_single_asset():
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
                    -0.01,
                    0.03,
                ],
            }
        )
    )

    strategy = MinimumVarianceStrategy()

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

    # Ignore metadata such as the pivot-created column name.
    pd.testing.assert_series_equal(
        result.weights.rename(None),
        expected,
    )


def test_minimum_variance_strategy_rejects_empty_data():
    strategy = MinimumVarianceStrategy()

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


def test_minimum_variance_strategy_rejects_missing_columns():
    strategy = MinimumVarianceStrategy()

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


def test_minimum_variance_strategy_rejects_missing_returns():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = None

    strategy = MinimumVarianceStrategy()

    with pytest.raises(
        ValueError,
        match="missing returns",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_minimum_variance_strategy_rejects_incomplete_return_matrix():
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

    strategy = MinimumVarianceStrategy()

    with pytest.raises(
        ValueError,
        match="Return matrix contains missing values",
    ):
        strategy(
            return_data,
            _build_window(),
        )


def test_minimum_variance_strategy_rejects_infinite_returns():
    data = _build_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = float("inf")

    strategy = MinimumVarianceStrategy()

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        strategy(
            data,
            _build_window(),
        )


def test_minimum_variance_strategy_is_callable():
    strategy = MinimumVarianceStrategy()

    assert callable(strategy)