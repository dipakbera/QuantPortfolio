from datetime import datetime
from typing import Sequence

from quantportfolio.backtesting.engine import (
    BacktestStrategy,
    run_backtest,
)
from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.data.benchmark import (
    load_benchmark_returns,
)
from quantportfolio.data.sources.base import (
    DataSource,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)
from quantportfolio.research.models import (
    ResearchReport,
)
from quantportfolio.research.report import (
    build_research_report,
)
from quantportfolio.returns.cleaning import (
    clean_initial_return_gaps,
)
from quantportfolio.returns.simple import (
    calculate_simple_returns,
)


def run_research_workflow(
    data_source: DataSource,
    symbols: Sequence[str],
    start: datetime,
    end: datetime,
    config: BacktestConfig,
    strategy: BacktestStrategy,
    benchmark_symbol: str | None = None,
    risk_free_rate: float = 0.0,
    observations_per_year: int = 252,
    confidence_level: float = 0.95,
) -> ResearchReport:
    """
    Run a complete portfolio research workflow.

    The workflow:

    1. Loads portfolio market data.
    2. Calculates simple close-to-close returns.
    3. Removes expected initial return gaps.
    4. Runs the configured backtest strategy.
    5. Evaluates performance, trading activity, and risk.
    6. Optionally loads and compares a benchmark.
    7. Returns a consolidated ResearchReport.

    Market-specific symbol conventions are intentionally left
    to the caller and data-source implementation.
    """

    market_data = data_source.get_daily_data(
        symbols=symbols,
        start=start,
        end=end,
    )

    raw_return_data = (
        calculate_simple_returns(
            market_data
        )
    )

    return_data = (
        clean_initial_return_gaps(
            raw_return_data
        )
    )

    backtest_result = run_backtest(
        return_data=return_data,
        config=config,
        strategy=strategy,
    )

    research_result = evaluate_backtest(
        backtest_result,
        return_data=return_data,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
    )

    benchmark_returns = None

    if benchmark_symbol is not None:
        benchmark_returns = (
            load_benchmark_returns(
                data_source=data_source,
                symbol=benchmark_symbol,
                start=start,
                end=end,
            )
        )

    return build_research_report(
        research_result=research_result,
        benchmark_returns=benchmark_returns,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
        confidence_level=confidence_level,
    )