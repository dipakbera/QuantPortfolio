from collections.abc import Callable

import pandas as pd

from quantportfolio.backtesting.capital import (
    calculate_portfolio_value_with_transaction_costs,
)

from quantportfolio.backtesting.costs import (
    calculate_initial_turnover,
    calculate_transaction_cost,
    calculate_turnover,
)
from quantportfolio.backtesting.models import (
    BacktestConfig,
    RebalanceWindow,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.backtesting.returns import (
    calculate_holding_period_result,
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
) -> BacktestResult:
    """
    Run a rolling portfolio backtest.

    For each rebalance window:

    1. Extract only estimation-period observations.
    2. Pass them and the window to the strategy.
    3. Obtain target portfolio weights.
    4. Record the target weights.
    5. Calculate turnover against the actual pre-rebalance
       portfolio weights.
    6. Apply transaction costs.
    7. Hold the target portfolio without trading during the
       holding period.
    8. Record portfolio returns and ending drifted weights.

    Initial turnover represents portfolio formation from cash.

    On later rebalances, turnover is calculated between the
    portfolio weights produced by market drift during the
    previous holding period and the new target weights.

    Transaction costs are applied to capital before the return
    observed at the rebalance timestamp.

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
    portfolio_weight_periods: list[pd.Series] = []

    turnover_values: list[float] = []
    transaction_cost_values: list[float] = []
    rebalance_timestamps: list[pd.Timestamp] = []

    pre_rebalance_weights: PortfolioWeights | None = None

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

        target_weights = strategy(
            estimation_data,
            window,
        )

        portfolio_weight_periods.append(
            target_weights.weights.rename(
                window.rebalance_timestamp
            )
        )

        if pre_rebalance_weights is None:
            turnover = calculate_initial_turnover(
                target_weights,
            )

            transaction_cost = (
                turnover
                * config.transaction_cost_rate
            )
        else:
            turnover = calculate_turnover(
                pre_rebalance_weights,
                target_weights,
            )

            transaction_cost = calculate_transaction_cost(
                pre_rebalance_weights,
                target_weights,
                config.transaction_cost_rate,
            )


        holding_result = calculate_holding_period_result(
            return_data=return_data,
            portfolio_weights=target_weights,
            window=window,
        )

        portfolio_return_periods.append(
            holding_result.portfolio_returns
        )

        rebalance_timestamps.append(
            window.rebalance_timestamp
        )

        turnover_values.append(
            turnover
        )

        transaction_cost_values.append(
            transaction_cost
        )

        # These are the actual weights present immediately
        # before the next rebalance after market drift.
        pre_rebalance_weights = (
            holding_result.ending_weights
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

    portfolio_returns.name = (
        "portfolio_return"
    )

    portfolio_weights = pd.DataFrame(
        portfolio_weight_periods
    ).sort_index(axis=1)

    portfolio_weights.index.name = (
        "timestamp"
    )

    rebalance_index = pd.DatetimeIndex(
        rebalance_timestamps,
        name="timestamp",
    )

    turnover = pd.Series(
        turnover_values,
        index=rebalance_index,
        name="turnover",
        dtype=float,
    )

    transaction_costs = pd.Series(
        transaction_cost_values,
        index=rebalance_index,
        name="transaction_cost",
        dtype=float,
    )


    portfolio_value = (
        calculate_portfolio_value_with_transaction_costs(
            portfolio_returns,
            config.initial_capital,
            transaction_costs,
        )
    )

    return BacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        portfolio_weights=portfolio_weights,
        turnover=turnover,
        transaction_costs=transaction_costs,
    )