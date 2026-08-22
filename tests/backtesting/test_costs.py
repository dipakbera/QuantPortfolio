import pandas as pd
import pytest

from quantportfolio.backtesting.costs import (
    calculate_transaction_cost,
    calculate_turnover,
    calculate_initial_turnover,
)
from quantportfolio.portfolio.models import PortfolioWeights


def test_turnover_is_symbol_aligned():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    new_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["MSFT", "AAPL"],
            dtype=float,
        )
    )

    turnover = calculate_turnover(
        previous_weights,
        new_weights,
    )

    assert turnover == pytest.approx(0.0)


def test_turnover_calculates_one_way_turnover():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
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

    turnover = calculate_turnover(
        previous_weights,
        new_weights,
    )

    assert turnover == pytest.approx(0.20)


def test_turnover_handles_new_symbol():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [1.0],
            index=["AAPL"],
            dtype=float,
        )
    )

    new_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    turnover = calculate_turnover(
        previous_weights,
        new_weights,
    )

    assert turnover == pytest.approx(0.50)


def test_turnover_handles_removed_symbol():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    new_weights = PortfolioWeights(
        weights=pd.Series(
            [1.0],
            index=["AAPL"],
            dtype=float,
        )
    )

    turnover = calculate_turnover(
        previous_weights,
        new_weights,
    )

    assert turnover == pytest.approx(0.50)


def test_transaction_cost_is_turnover_times_rate():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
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

    cost = calculate_transaction_cost(
        previous_weights,
        new_weights,
        transaction_cost_rate=0.001,
    )

    assert cost == pytest.approx(0.0002)


def test_transaction_cost_is_zero_when_rate_is_zero():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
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

    cost = calculate_transaction_cost(
        previous_weights,
        new_weights,
        transaction_cost_rate=0.0,
    )

    assert cost == pytest.approx(0.0)


def test_transaction_cost_rejects_negative_rate():
    previous_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    new_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["MSFT", "AAPL"],
            dtype=float,
        )
    )

    with pytest.raises(
            ValueError,
            match="Transaction cost rate",
    ):
        calculate_transaction_cost(
            previous_weights,
            new_weights,
            transaction_cost_rate=-0.001,
        )

def test_initial_turnover_equals_absolute_weight_sum():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["MSFT", "AAPL"],
            dtype=float,
        )
    )

    turnover = calculate_initial_turnover(
        portfolio_weights,
    )

    assert turnover == pytest.approx(1.0)

def test_initial_turnover_is_symbol_independent():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    turnover = calculate_initial_turnover(
        portfolio_weights,
    )

    assert turnover == pytest.approx(1.0)

def test_initial_turnover_rejects_invalid_weights():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, float("nan")],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="Portfolio weights",
    ):
        calculate_initial_turnover(
            portfolio_weights,
        )
