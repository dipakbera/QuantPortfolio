import pandas as pd

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.models import StrategyConfig
from quantportfolio.strategy.validation import (
    validate_estimation_data,
    validate_strategy_config,
    validate_strategy_output,
)


class MeanReturnStrategy:
    """
    Allocate portfolio weights proportionally to historical
    mean returns.

    Only positive expected returns receive capital.

    For positive mean returns:

        w_i = mu_i / sum(mu)

    If no asset has a positive mean return, the strategy falls
    back to equal weighting.
    """

    def __init__(
        self,
        config: StrategyConfig | None = None,
    ) -> None:
        self.config = (
            config
            if config is not None
            else StrategyConfig()
        )

        validate_strategy_config(
            self.config
        )

    def __call__(
        self,
        estimation_data: ReturnData,
        window: RebalanceWindow,
    ) -> PortfolioWeights:
        validate_estimation_data(
            estimation_data
        )

        mean_returns = (
            estimation_data.frame
            .groupby("symbol")["return"]
            .mean()
            .sort_index()
        )

        positive_returns = mean_returns.clip(
            lower=0.0
        )

        total = float(
            positive_returns.sum()
        )

        if total <= 0.0:
            weights = pd.Series(
                1.0 / len(mean_returns),
                index=mean_returns.index,
                dtype=float,
            )
        else:
            weights = (
                positive_returns / total
            )

        weights = weights.clip(
            lower=self.config.min_weight,
            upper=self.config.max_weight,
        )

        weights = (
                weights / weights.sum()
        )

        # Keep PortfolioWeights metadata consistent
        # across strategy implementations.
        weights.index.name = None
        weights.name = None

        result = PortfolioWeights(
            weights=weights
        )

        validate_strategy_output(
            result
        )

        return result