from quantportfolio.strategy.base import (
    PortfolioStrategy,
)


def test_portfolio_strategy_protocol_is_available():
    assert PortfolioStrategy is not None