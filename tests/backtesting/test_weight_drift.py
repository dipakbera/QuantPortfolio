import pandas as pd
import pytest

from quantportfolio.backtesting.returns import (
    calculate_drifted_weights,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)
from quantportfolio.returns.models import (
    ReturnData,
)


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=2,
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
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.10,
                    0.00,
                    0.00,
                    0.00,
                ],
            }
        )
    )


def test_calculate_drifted_weights_returns_portfolio_weights():
    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    result = calculate_drifted_weights(
        return_data=_build_return_data(),
        portfolio_weights=initial_weights,
    )

    assert isinstance(
        result,
        PortfolioWeights,
    )


def test_calculate_drifted_weights_reflects_asset_performance():
    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    result = calculate_drifted_weights(
        return_data=_build_return_data(),
        portfolio_weights=initial_weights,
    )

    # Initial capital:
    #
    # AAPL = 0.50
    # MSFT = 0.50
    #
    # After AAPL gains 10%:
    #
    # AAPL value = 0.50 * 1.10 = 0.55
    # MSFT value = 0.50 * 1.00 = 0.50
    #
    # Total = 1.05
    #
    # Drifted weights:
    #
    # AAPL = 0.55 / 1.05
    # MSFT = 0.50 / 1.05

    assert result.weights["AAPL"] == pytest.approx(
        0.55 / 1.05
    )

    assert result.weights["MSFT"] == pytest.approx(
        0.50 / 1.05
    )


def test_calculate_drifted_weights_remains_fully_invested():
    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    result = calculate_drifted_weights(
        return_data=_build_return_data(),
        portfolio_weights=initial_weights,
    )

    assert result.weights.sum() == pytest.approx(
        1.0
    )


def test_calculate_drifted_weights_handles_multiple_periods():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=2,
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
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.10,
                    0.00,
                    0.10,
                    0.00,
                ],
            }
        )
    )

    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    result = calculate_drifted_weights(
        return_data=return_data,
        portfolio_weights=initial_weights,
    )

    aapl_value = (
        0.50
        * 1.10
        * 1.10
    )

    msft_value = 0.50

    total = (
        aapl_value
        + msft_value
    )

    assert result.weights["AAPL"] == pytest.approx(
        aapl_value / total
    )

    assert result.weights["MSFT"] == pytest.approx(
        msft_value / total
    )


def test_calculate_drifted_weights_preserves_symbol_alignment():
    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=[
                "MSFT",
                "AAPL",
            ],
            dtype=float,
        )
    )

    result = calculate_drifted_weights(
        return_data=_build_return_data(),
        portfolio_weights=initial_weights,
    )

    assert list(result.weights.index) == [
        "MSFT",
        "AAPL",
    ]


def test_calculate_drifted_weights_rejects_missing_asset_returns():
    timestamp = pd.Timestamp(
        "2024-01-01"
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamp,
                ],
                "symbol": [
                    "AAPL",
                ],
                "return": [
                    0.01,
                ],
            }
        )
    )

    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=[
                "AAPL",
                "MSFT",
            ],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="missing portfolio asset returns",
    ):
        calculate_drifted_weights(
            return_data=return_data,
            portfolio_weights=initial_weights,
        )


def test_calculate_drifted_weights_rejects_duplicate_observations():
    timestamp = pd.Timestamp(
        "2024-01-01"
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamp,
                    timestamp,
                    timestamp,
                ],
                "symbol": [
                    "AAPL",
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.01,
                    0.02,
                    0.03,
                ],
            }
        )
    )

    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=[
                "AAPL",
                "MSFT",
            ],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="duplicate timestamp-symbol pairs",
    ):
        calculate_drifted_weights(
            return_data=return_data,
            portfolio_weights=initial_weights,
        )


def test_calculate_drifted_weights_rejects_return_at_or_below_minus_one():
    timestamp = pd.Timestamp(
        "2024-01-01"
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamp,
                    timestamp,
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    -1.0,
                    0.0,
                ],
            }
        )
    )

    initial_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=[
                "AAPL",
                "MSFT",
            ],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="greater than -1",
    ):
        calculate_drifted_weights(
            return_data=return_data,
            portfolio_weights=initial_weights,
        )