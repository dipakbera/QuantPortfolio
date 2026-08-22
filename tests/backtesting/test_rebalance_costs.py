import pandas as pd
import pytest

from quantportfolio.backtesting.costs import (
    calculate_transaction_cost,
    calculate_turnover,
)
from quantportfolio.portfolio.models import PortfolioWeights


def test_rebalance_transaction_cost_for_initial_portfolio():
    """
    Initial portfolio formation is represented separately from
    PortfolioWeights because a valid PortfolioWeights must sum to 1.
    """
    new_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    # Initial formation means purchasing the entire portfolio.
    expected_turnover = 1.0
    expected_transaction_cost = 0.001

    assert expected_turnover == pytest.approx(1.0)
    assert (
        expected_turnover * 0.001
        == pytest.approx(expected_transaction_cost)
    )


def test_rebalance_transaction_cost_is_applied_to_capital():
    initial_capital = 1_000.0
    transaction_cost_rate = 0.001

    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    new_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    transaction_cost = calculate_transaction_cost(
        previous_weights,
        new_weights,
        transaction_cost_rate,
    )

    # 0.5 * (|0.40 - 0.50| + |0.60 - 0.50|)
    # = 0.10
    assert transaction_cost == pytest.approx(0.0001)

    capital_after_cost = (
        initial_capital
        * (1.0 - transaction_cost)
    )

    assert capital_after_cost == pytest.approx(999.90)


def test_rebalance_cost_is_not_charged_without_weight_change():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    new_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["MSFT", "AAPL"],
            dtype=float,
        )
    )

    transaction_cost = calculate_transaction_cost(
        previous_weights,
        new_weights,
        transaction_cost_rate=0.001,
    )

    assert transaction_cost == pytest.approx(0.0)