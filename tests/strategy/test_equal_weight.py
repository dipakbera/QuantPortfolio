import pandas as pd
import pytest

from quantportfolio.backtesting.models import (
    RebalanceWindow,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)
from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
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
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                ],
                "return": [
                    0.01,
                    0.02,
                    0.03,
                    0.04,
                    0.05,
                    0.06,
                ],
            }
        )
    )


def _build_window() -> RebalanceWindow:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
    )

    return RebalanceWindow(
        estimation_start=timestamps[0],
        estimation_end=timestamps[1],
        rebalance_timestamp=timestamps[2],
        holding_start=timestamps[2],
        holding_end=timestamps[2],
    )


def test_equal_weight_strategy_assigns_equal_weights():
    strategy = EqualWeightStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert isinstance(
        result,
        PortfolioWeights,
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


def test_equal_weight_strategy_is_fully_invested():
    strategy = EqualWeightStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert result.weights.sum() == pytest.approx(1.0)


def test_equal_weight_strategy_uses_unique_symbols():
    strategy = EqualWeightStrategy()

    result = strategy(
        _build_return_data(),
        _build_window(),
    )

    assert list(result.weights.index) == [
        "AAPL",
        "MSFT",
    ]


def test_equal_weight_strategy_handles_missing_first_return():
    return_data = _build_return_data()

    return_data.frame.loc[
        return_data.frame.index[0],
        "return",
    ] = None

    strategy = EqualWeightStrategy()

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


def test_equal_weight_strategy_rejects_empty_data():
    strategy = EqualWeightStrategy()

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


def test_equal_weight_strategy_rejects_missing_columns():
    strategy = EqualWeightStrategy()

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


def test_equal_weight_strategy_rejects_no_valid_returns():
    strategy = EqualWeightStrategy()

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
                "return": [
                    None,
                    None,
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="no assets with valid returns",
    ):
        strategy(
            invalid_data,
            _build_window(),
        )


def test_equal_weight_strategy_is_callable():
    strategy = EqualWeightStrategy()

    assert callable(strategy)