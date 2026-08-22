from collections.abc import Callable

import pandas as pd

from quantportfolio.backtesting.models import (
    BacktestConfig,
    RebalanceWindow,
)
from quantportfolio.backtesting.returns import (
    calculate_holding_period_returns,
)
from quantportfolio.backtesting.schedule import (
    build_rebalance_schedule,
)
from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData


BacktestStrategy = Callable[
    [ReturnData, RebalanceWindow],
    PortfolioWeights,
]


def run_backtest(
    return_data: ReturnData,
    config: BacktestConfig,
    strategy: BacktestStrategy,
) -> pd.Series:
    """
    Run a rolling portfolio backtest.

    For each rebalance window:

    1. Extract only the estimation-period return observations.
    2. Pass those observations and the window to the strategy.
    3. Obtain portfolio weights from the strategy.
    4. Calculate holding-period portfolio returns using those weights.

    The resulting holding-period return series are concatenated
    chronologically into one portfolio return series.

    The strategy is never given observations from the future
    holding period.
    """
    schedule = build_rebalance_schedule(
        return_data.frame["timestamp"]
        .drop_duplicates()
        .sort_values()
        .reset_index(drop=True)
        .pipe(pd.DatetimeIndex),
        config,
    )

    portfolio_return_periods: list[pd.Series] = []

    for window in schedule:
        estimation_frame = return_data.frame.loc[
            (
                return_data.frame["timestamp"]
                >= window.estimation_start
            )
            & (
                return_data.frame["timestamp"]
                <= window.estimation_end
            )
        ].copy()

        if estimation_frame.empty:
            raise ValueError(
                "Return data does not contain the estimation period."
            )

        estimation_data = ReturnData(
            frame=estimation_frame
        )

        portfolio_weights = strategy(
            estimation_data,
            window,
        )

        holding_returns = calculate_holding_period_returns(
            return_data,
            portfolio_weights,
            window,
        )

        portfolio_return_periods.append(
            holding_returns
        )

    if not portfolio_return_periods:
        raise ValueError(
            "Backtest did not produce any holding-period returns."
        )

    portfolio_returns = pd.concat(
        portfolio_return_periods
    ).sort_index()

    if portfolio_returns.index.has_duplicates:
        raise ValueError(
            "Backtest produced duplicate portfolio return timestamps."
        )

    portfolio_returns.name = "portfolio_return"

    return portfolio_returns