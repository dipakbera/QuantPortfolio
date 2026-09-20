import pandas as pd

from quantportfolio.signals import (
    InvestmentIndication,
    analyze_stock_signal,
)


def _build_prices():
    dates = pd.date_range(
        "2025-01-01",
        periods=80,
        freq="D",
    )

    prices = pd.Series(
        [100.0 + i * 0.8 for i in range(80)],
        index=dates,
    )

    benchmark = pd.Series(
        [100.0 + i * 0.3 for i in range(80)],
        index=dates,
    )

    return prices, benchmark


def test_stock_signal_analysis_returns_current_indication_and_evaluation():
    prices, benchmark = _build_prices()

    result = analyze_stock_signal(
        prices,
        benchmark,
        trend_window=20,
        momentum_periods=10,
        volatility_recent_window=10,
        volatility_reference_window=10,
        relative_strength_periods=10,
    )

    assert (
        result.composite.indication
        in {
            InvestmentIndication.ACCUMULATE,
            InvestmentIndication.HOLD,
            InvestmentIndication.REDUCE,
            InvestmentIndication.NO_SIGNAL,
        }
    )

    assert not result.signal_history.empty
    assert not result.backtest.portfolio_value.empty
    assert result.evaluation.strategy is not None
    assert result.evaluation.buy_and_hold is not None


def test_stock_signal_analysis_preserves_latest_signal_evidence():
    prices, benchmark = _build_prices()

    result = analyze_stock_signal(
        prices,
        benchmark,
        trend_window=20,
        momentum_periods=10,
        volatility_recent_window=10,
        volatility_reference_window=10,
        relative_strength_periods=10,
    )

    latest_history = result.signal_history.iloc[-1]

    assert latest_history["trend"] == result.trend.direction.value
    assert latest_history["momentum"] == result.momentum.direction.value
    assert (
        latest_history["volatility"]
        == result.volatility.direction.value
    )
    assert (
        latest_history["relative_strength"]
        == result.relative_strength.direction.value
    )
    assert (
        latest_history["indication"]
        == result.composite.indication.value
    )