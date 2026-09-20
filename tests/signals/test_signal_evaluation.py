import pandas as pd
import pytest

from quantportfolio.analytics.performance import (
    calculate_total_return,
)
from quantportfolio.signals import (
    backtest_signal_strategy,
    evaluate_signal_backtest,
)


def _build_result():
    dates = pd.date_range(
        "2026-01-01",
        periods=5,
        freq="D",
    )

    prices = pd.Series(
        [
            100.0,
            110.0,
            121.0,
            108.9,
            119.79,
        ],
        index=dates,
    )

    signals = pd.DataFrame(
        {
            "indication": [
                "no_signal",
                "accumulate",
                "hold",
                "reduce",
                "hold",
            ]
        },
        index=dates,
    )

    return backtest_signal_strategy(
        prices,
        signals,
        initial_capital=100.0,
        transaction_cost_rate=0.0,
    )


def test_signal_evaluation_uses_strategy_backtest_returns():
    result = _build_result()

    evaluation = evaluate_signal_backtest(
        result,
        observations_per_year=252,
    )

    expected_total_return = calculate_total_return(
        result.portfolio_returns
    )

    assert (
        evaluation.strategy.total_return
        == pytest.approx(expected_total_return)
    )


def test_signal_evaluation_compares_strategy_with_buy_and_hold():
    result = _build_result()

    evaluation = evaluate_signal_backtest(
        result,
        observations_per_year=252,
    )

    assert (
        evaluation.strategy.total_return
        != pytest.approx(
            evaluation.buy_and_hold.total_return
        )
    )

    assert evaluation.strategy.maximum_drawdown <= 0.0
    assert evaluation.buy_and_hold.maximum_drawdown <= 0.0