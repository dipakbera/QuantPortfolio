import pandas as pd
import pytest

from quantportfolio.backtesting.models import (
    HoldingPeriodResult,
    RebalanceWindow,
)
from quantportfolio.backtesting.returns import (
    calculate_holding_period_result,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)
from quantportfolio.returns.models import (
    ReturnData,
)


def _build_window() -> RebalanceWindow:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=2,
        freq="B",
    )

    return RebalanceWindow(
        estimation_start=timestamps[0],
        estimation_end=timestamps[0],
        rebalance_timestamp=timestamps[0],
        holding_start=timestamps[0],
        holding_end=timestamps[1],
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
                    0.10,
                    0.00,
                ],
            }
        )
    )


def _build_weights() -> PortfolioWeights:
    return PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=[
                "AAPL",
                "MSFT",
            ],
            dtype=float,
        )
    )


def test_holding_period_result_returns_structured_result():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    assert isinstance(
        result,
        HoldingPeriodResult,
    )


def test_first_period_return_uses_target_weights():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    # 50% AAPL * 10%
    # + 50% MSFT * 0%
    assert (
        result.portfolio_returns.iloc[0]
        == pytest.approx(0.05)
    )


def test_second_period_return_uses_drifted_weights():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    # After period one:
    #
    # AAPL value = 0.50 * 1.10 = 0.55
    # MSFT value = 0.50
    #
    # AAPL weight = 0.55 / 1.05
    #
    # Second-period portfolio return therefore is:
    #
    # (0.55 / 1.05) * 10%

    expected = (
        0.55
        / 1.05
        * 0.10
    )

    assert (
        result.portfolio_returns.iloc[1]
        == pytest.approx(expected)
    )


def test_holding_period_result_differs_from_daily_rebalanced_portfolio():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    assert (
        result.portfolio_returns.iloc[1]
        > 0.05
    )


def test_ending_weights_match_buy_and_hold_growth():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    aapl_ending_value = (
        0.50
        * 1.10
        * 1.10
    )

    msft_ending_value = 0.50

    total = (
        aapl_ending_value
        + msft_ending_value
    )

    assert (
        result.ending_weights.weights["AAPL"]
        == pytest.approx(
            aapl_ending_value / total
        )
    )

    assert (
        result.ending_weights.weights["MSFT"]
        == pytest.approx(
            msft_ending_value / total
        )
    )


def test_ending_weights_are_fully_invested():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    assert (
        result.ending_weights.weights.sum()
        == pytest.approx(1.0)
    )


def test_portfolio_return_compounding_matches_asset_value_growth():
    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=_build_weights(),
        window=_build_window(),
    )

    portfolio_growth = float(
        (
            1.0
            + result.portfolio_returns
        ).prod()
    )

    expected_growth = (
        0.50 * 1.10 * 1.10
        + 0.50
    )

    assert portfolio_growth == pytest.approx(
        expected_growth
    )


def test_holding_period_result_preserves_weight_symbol_order():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=[
                "MSFT",
                "AAPL",
            ],
            dtype=float,
        )
    )

    result = calculate_holding_period_result(
        return_data=_build_return_data(),
        portfolio_weights=weights,
        window=_build_window(),
    )

    assert list(
        result.ending_weights.weights.index
    ) == [
        "MSFT",
        "AAPL",
    ]


def test_holding_period_result_rejects_missing_asset_return():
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

    window = RebalanceWindow(
        estimation_start=timestamp,
        estimation_end=timestamp,
        rebalance_timestamp=timestamp,
        holding_start=timestamp,
        holding_end=timestamp,
    )

    with pytest.raises(
        ValueError,
        match="missing portfolio asset returns",
    ):
        calculate_holding_period_result(
            return_data=return_data,
            portfolio_weights=_build_weights(),
            window=window,
        )


def test_holding_period_result_rejects_return_at_or_below_minus_one():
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

    window = RebalanceWindow(
        estimation_start=timestamp,
        estimation_end=timestamp,
        rebalance_timestamp=timestamp,
        holding_start=timestamp,
        holding_end=timestamp,
    )

    with pytest.raises(
        ValueError,
        match="greater than -1",
    ):
        calculate_holding_period_result(
            return_data=return_data,
            portfolio_weights=_build_weights(),
            window=window,
        )