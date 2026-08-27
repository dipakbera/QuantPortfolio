from typing import Protocol

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData


class PortfolioStrategy(Protocol):
    """
    Common interface for all portfolio strategies.

    A strategy receives historical estimation data and a
    rebalance window, then returns portfolio weights.
    """

    def __call__(
        self,
        estimation_data: ReturnData,
        window: RebalanceWindow,
    ) -> PortfolioWeights:
        ...