import pandas as pd

from quantportfolio.backtesting.models import RebalanceWindow
from quantportfolio.optimization.maximum_sharpe import (
    optimize_maximum_sharpe,
)
from quantportfolio.optimization.models import (
    PortfolioConstraints,
)
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.models import StrategyConfig
from quantportfolio.strategy.validation import (
    validate_estimation_data,
    validate_strategy_config,
    validate_strategy_output,
)


class MaximumSharpeStrategy:
    """
    Construct a long-only maximum-Sharpe portfolio.

    The strategy converts estimation-period returns into
    expected returns and a covariance matrix, then delegates
    portfolio optimization to QuantPortfolio's canonical
    maximum-Sharpe optimizer.

    Optimization problem:

        maximize

            (w.T mu - rf)
            ----------------
            sqrt(w.T Sigma w)

    subject to:

        sum(w) = 1

        min_weight <= w_i <= max_weight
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

        returns = (
            estimation_data.frame
            .pivot(
                index="timestamp",
                columns="symbol",
                values="return",
            )
            .sort_index()
        )

        if returns.isna().any().any():
            raise ValueError(
                "Return matrix contains missing values."
            )

        symbols = returns.columns

        if len(symbols) == 1:
            weights = pd.Series(
                [1.0],
                index=pd.Index(
                    [symbols[0]]
                ),
                dtype=float,
            )

            result = PortfolioWeights(
                weights=weights
            )

            validate_strategy_output(
                result
            )

            return result

        mean_returns = (
            returns
            .mean()
            .astype(float)
        )

        covariance_matrix = (
            returns
            .cov()
        )

        lower_bounds = pd.Series(
            self.config.min_weight,
            index=symbols,
            dtype=float,
        )

        upper_bounds = pd.Series(
            self.config.max_weight,
            index=symbols,
            dtype=float,
        )

        constraints = PortfolioConstraints(
            lower_bounds=lower_bounds,
            upper_bounds=upper_bounds,
        )

        periodic_risk_free_rate = (
                (1.0 + self.config.risk_free_rate)
                ** (
                        1.0
                        / self.config.observations_per_year
                )
                - 1.0
        )

        optimization_result = (
            optimize_maximum_sharpe(
                mean_returns=mean_returns,
                covariance_matrix=covariance_matrix,
                constraints=constraints,
                risk_free_rate=(
                    periodic_risk_free_rate
                ),
            )
        )

        weights = (
            optimization_result
            .portfolio_weights
            .weights
            .copy()
        )

        # Keep PortfolioWeights metadata consistent across
        # strategy implementations.
        weights.index.name = None
        weights.name = None

        result = PortfolioWeights(
            weights=weights
        )

        validate_strategy_output(
            result
        )

        return result