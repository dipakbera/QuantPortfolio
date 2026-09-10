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
from quantportfolio.returns.alignment import (
    align_return_data_to_common_calendar,
)
from quantportfolio.returns.cleaning import (
    clean_initial_return_gaps,
)
from quantportfolio.returns.simple import (
    calculate_simple_returns,
)


def _validate_research_workflow_inputs(
    data_source: DataSource,
    symbols: Sequence[str],
    start: datetime,
    end: datetime,
    config: BacktestConfig,
    strategy: BacktestStrategy,
    benchmark_symbol: str | None,
) -> tuple[tuple[str, ...], str | None]:
    """
    Validate and normalize the public research-workflow inputs.

    Returns:
        Normalized portfolio symbols and benchmark symbol.
    """

    if (
        not hasattr(
            data_source,
            "get_daily_data",
        )
        or not callable(
            data_source.get_daily_data
        )
    ):
        raise ValueError(
            "Data source must implement callable get_daily_data."
        )

    if isinstance(
        symbols,
        (str, bytes),
    ):
        raise ValueError(
            "Symbols must be a sequence of non-empty strings."
        )

    try:
        symbol_list = list(symbols)
    except TypeError as exc:
        raise ValueError(
            "Symbols must be a sequence of non-empty strings."
        ) from exc

    if not symbol_list:
        raise ValueError(
            "Symbols must contain at least one symbol."
        )

    if any(
        not isinstance(symbol, str)
        or not symbol.strip()
        for symbol in symbol_list
    ):
        raise ValueError(
            "Symbols must contain only non-empty strings."
        )

    normalized_symbols = tuple(
        symbol.strip()
        for symbol in symbol_list
    )

    if len(
        set(normalized_symbols)
    ) != len(
        normalized_symbols
    ):
        raise ValueError(
            "Symbols must not contain duplicate symbols."
        )

    if not isinstance(
        start,
        datetime,
    ):
        raise ValueError(
            "Start must be a datetime."
        )

    if not isinstance(
        end,
        datetime,
    ):
        raise ValueError(
            "End must be a datetime."
        )

    if start >= end:
        raise ValueError(
            "Start must be earlier than end."
        )

    if not isinstance(
        config,
        BacktestConfig,
    ):
        raise ValueError(
            "Config must be a BacktestConfig."
        )

    if not callable(
        strategy
    ):
        raise ValueError(
            "Strategy must be callable."
        )

    normalized_benchmark = None

    if benchmark_symbol is not None:
        if (
            not isinstance(
                benchmark_symbol,
                str,
            )
            or not benchmark_symbol.strip()
        ):
            raise ValueError(
                "Benchmark symbol must be a non-empty string."
            )

        normalized_benchmark = (
            benchmark_symbol.strip()
        )

    return (
        normalized_symbols,
        normalized_benchmark,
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

    1. Validates and normalizes public inputs.
    2. Loads portfolio market data.
    3. Calculates simple close-to-close returns.
    4. Removes expected initial return gaps.
    5. Aligns assets to their common observation calendar.
    6. Runs the configured backtest strategy.
    7. Evaluates performance, trading activity, and risk.
    8. Optionally loads and compares a benchmark.
    9. Returns a consolidated ResearchReport.

    Market-specific symbol conventions are intentionally left
    to the caller and data-source implementation.
    """

    (
        normalized_symbols,
        normalized_benchmark_symbol,
    ) = _validate_research_workflow_inputs(
        data_source=data_source,
        symbols=symbols,
        start=start,
        end=end,
        config=config,
        strategy=strategy,
        benchmark_symbol=benchmark_symbol,
    )

    market_data = data_source.get_daily_data(
        symbols=normalized_symbols,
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

    return_data = (
        align_return_data_to_common_calendar(
            return_data,
            minimum_observations=(
                config.lookback_observations
                + 1
            ),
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

    if normalized_benchmark_symbol is not None:
        benchmark_returns = (
            load_benchmark_returns(
                data_source=data_source,
                symbol=(
                    normalized_benchmark_symbol
                ),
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