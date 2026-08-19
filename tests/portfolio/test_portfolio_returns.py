import pandas as pd
import pytest

from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.portfolio.returns import calculate_portfolio_return


def test_calculate_portfolio_return():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    mean_returns = pd.Series(
        [0.10, 0.05],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    result = calculate_portfolio_return(
        weights,
        mean_returns,
    )

    assert result == pytest.approx(0.07)

def test_calculate_portfolio_return_aligns_by_symbol():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.60],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    # Deliberately reversed order.
    mean_returns = pd.Series(
        [0.05, 0.10],
        index=["MSFT", "AAPL"],
        dtype=float,
    )

    result = calculate_portfolio_return(
        weights,
        mean_returns,
    )

    assert result == pytest.approx(0.07)

def test_calculate_portfolio_return_rejects_missing_asset_return():
    weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.35, 0.25],
            index=["AAPL", "MSFT", "GOOG"],
            dtype=float,
        )
    )

    mean_returns = pd.Series(
        [0.10, 0.05],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Mean returns are missing",
    ):
        calculate_portfolio_return(
            weights,
            mean_returns,
        )