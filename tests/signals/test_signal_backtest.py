import pandas as pd
import pytest

from quantportfolio.signals import (
    backtest_signal_strategy,
)


def test_signal_backtest_applies_signal_to_next_period():
    dates = pd.date_range(
        "2026-01-01",
        periods=4,
        freq="D",
    )

    prices = pd.Series(
        [100.0, 110.0, 121.0, 108.9],
        index=dates,
    )

    signals = pd.DataFrame(
        {
            "indication": [
                "no_signal",
                "accumulate",
                "hold",
                "reduce",
            ]
        },
        index=dates,
    )

    result = backtest_signal_strategy(
        prices,
        signals,
        initial_capital=100.0,
    )

    # Day 1 signal is NO_SIGNAL, so the first +10%
    # price move must not be captured.
    assert result.portfolio_value.iloc[1] == pytest.approx(100.0)

    # ACCUMULATE on day 2 applies to day 2 -> day 3.
    assert result.portfolio_value.iloc[2] == pytest.approx(110.0)

    # HOLD preserves the invested state for day 3 -> day 4.
    assert result.portfolio_value.iloc[3] == pytest.approx(99.0)


def test_signal_backtest_charges_cost_only_when_exposure_changes():
    dates = pd.date_range(
        "2026-01-01",
        periods=4,
        freq="D",
    )

    prices = pd.Series(
        [100.0, 100.0, 100.0, 100.0],
        index=dates,
    )

    signals = pd.DataFrame(
        {
            "indication": [
                "accumulate",
                "hold",
                "reduce",
                "hold",
            ]
        },
        index=dates,
    )

    result = backtest_signal_strategy(
        prices,
        signals,
        initial_capital=100.0,
        transaction_cost_rate=0.01,
    )

    assert result.turnover.tolist() == [
        1.0,
        0.0,
        1.0,
        0.0,
    ]

    assert result.transaction_costs.iloc[0] == pytest.approx(1.0)
    assert result.transaction_costs.iloc[1] == pytest.approx(0.0)

    # After the first 1% entry cost, capital is 99.
    # Exiting later costs another 1% of 99 = 0.99.
    assert result.transaction_costs.iloc[2] == pytest.approx(0.99)

    assert result.portfolio_value.iloc[-1] == pytest.approx(98.01)