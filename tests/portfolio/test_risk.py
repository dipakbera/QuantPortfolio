import pandas as pd
import pytest

from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.portfolio.risk import calculate_portfolio_variance
from quantportfolio.portfolio.risk import calculate_portfolio_volatility


def test_calculate_portfolio_variance():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
    )

    result = calculate_portfolio_variance(
        weights,
        covariance_matrix,
    )

    expected = (
        (0.40 ** 2 * 0.04)
        + (0.60 ** 2 * 0.09)
        + (2 * 0.40 * 0.60 * 0.01)
    )

    assert result == pytest.approx(expected)

def test_calculate_portfolio_variance_aligns_by_symbol():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    # Deliberately reversed row and column order.
    covariance_matrix = pd.DataFrame(
        [
            [0.09, 0.01],
            [0.01, 0.04],
        ],
        index=["MSFT", "AAPL"],
        columns=["MSFT", "AAPL"],
    )

    result = calculate_portfolio_variance(
        weights,
        covariance_matrix,
    )

    assert result == pytest.approx(0.0436)

def test_calculate_portfolio_variance_rejects_missing_asset():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    covariance_matrix = pd.DataFrame(
        [[0.04]],
        index=["AAPL"],
        columns=["AAPL"],
    )

    with pytest.raises(
        ValueError,
        match="Covariance matrix is missing",
    ):
        calculate_portfolio_variance(
            weights,
            covariance_matrix,
        )

def test_calculate_portfolio_volatility():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
    )

    result = calculate_portfolio_volatility(
        weights,
        covariance_matrix,
    )

    assert result == pytest.approx(
        0.2088061302,
    )

def test_calculate_portfolio_volatility_aligns_by_symbol():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    # Deliberately reversed row and column order.
    covariance_matrix = pd.DataFrame(
        [
            [0.09, 0.01],
            [0.01, 0.04],
        ],
        index=["MSFT", "AAPL"],
        columns=["MSFT", "AAPL"],
    )

    result = calculate_portfolio_volatility(
        weights,
        covariance_matrix,
    )

    assert result == pytest.approx(
        0.2088061302,
    )

def test_portfolio_volatility_is_square_root_of_variance():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
    )

    variance = calculate_portfolio_variance(
        weights,
        covariance_matrix,
    )

    volatility = calculate_portfolio_volatility(
        weights,
        covariance_matrix,
    )

    assert volatility ** 2 == pytest.approx(variance)