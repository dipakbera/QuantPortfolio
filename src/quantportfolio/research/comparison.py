from collections.abc import Mapping

import pandas as pd

from quantportfolio.backtesting.engine import (
    BacktestStrategy,
    run_backtest,
)
from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)
from quantportfolio.research.models import (
    ResearchResult,
    StrategyComparisonResult,
)
from quantportfolio.returns.models import (
    ReturnData,
)


def _validate_strategies(
    strategies: Mapping[
        str,
        BacktestStrategy,
    ],
) -> None:
    """
    Validate the collection of strategies supplied for
    comparison.
    """

    if not isinstance(
        strategies,
        Mapping,
    ):
        raise ValueError(
            "Strategies must be a mapping."
        )

    if not strategies:
        raise ValueError(
            "At least one strategy is required."
        )

    for name, strategy in strategies.items():
        if (
            not isinstance(name, str)
            or not name.strip()
        ):
            raise ValueError(
                "Strategy names must be non-empty strings."
            )

        if not callable(strategy):
            raise ValueError(
                "Each strategy must be callable."
            )


def _build_comparison_table(
    results: Mapping[
        str,
        ResearchResult,
    ],
) -> pd.DataFrame:
    """
    Convert evaluated strategy results into a comparison table.
    """

    rows: list[dict[str, float | str]] = []

    for strategy_name, result in results.items():
        rows.append(
            {
                "strategy": strategy_name,
                "total_return": (
                    result.performance.total_return
                ),
                "annualized_return": (
                    result.performance.annualized_return
                ),
                "annualized_volatility": (
                    result.performance
                    .annualized_volatility
                ),
                "sharpe_ratio": (
                    result.performance.sharpe_ratio
                ),
                "maximum_drawdown": (
                    result.performance.maximum_drawdown
                ),
                "total_turnover": (
                    result.trading.total_turnover
                ),
                "average_turnover": (
                    result.trading.average_turnover
                ),
                "total_transaction_costs": (
                    result.trading
                    .total_transaction_costs
                ),
            }
        )

    comparison = (
        pd.DataFrame(rows)
        .set_index("strategy")
    )

    comparison.index.name = "strategy"

    return comparison


def compare_strategies(
    return_data: ReturnData,
    config: BacktestConfig,
    strategies: Mapping[
        str,
        BacktestStrategy,
    ],
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
) -> StrategyComparisonResult:
    """
    Run and evaluate multiple portfolio strategies using the
    same market data and backtest configuration.

    Each strategy therefore receives an identical estimation
    history, rebalance schedule, transaction-cost assumption,
    and evaluation convention.
    """

    _validate_strategies(
        strategies
    )

    research_results: dict[
        str,
        ResearchResult,
    ] = {}

    for strategy_name, strategy in strategies.items():
        backtest_result = run_backtest(
            return_data=return_data,
            config=config,
            strategy=strategy,
        )

        research_results[
            strategy_name
        ] = evaluate_backtest(
            backtest_result,
            return_data=return_data,
            risk_free_rate=risk_free_rate,
            observations_per_year=(
                observations_per_year
            ),
        )

    comparison = _build_comparison_table(
        research_results
    )

    return StrategyComparisonResult(
        results=research_results,
        comparison=comparison,
    )