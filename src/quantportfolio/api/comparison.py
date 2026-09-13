from quantportfolio.api.models import (
    ResearchRequest,
    StrategyComparisonItem,
    StrategyComparisonRequest,
    StrategyComparisonResponse,
)
from quantportfolio.api.research import (
    execute_research_request,
)
from quantportfolio.data.sources.base import (
    DataSource,
)
from quantportfolio.data.sources.cache import (
    CachingDataSource,
)

def execute_strategy_comparison(
    request: StrategyComparisonRequest,
    data_source: DataSource,
) -> StrategyComparisonResponse:
    cached_data_source = (
        CachingDataSource(
            data_source
        )
    )
    results: list[
        StrategyComparisonItem
    ] = []

    for strategy in request.strategies:
        research_request = ResearchRequest(
            symbols=request.symbols,
            start_date=request.start_date,
            end_date=request.end_date,
            strategy=strategy,
            initial_capital=(
                request.initial_capital
            ),
            lookback_observations=(
                request.lookback_observations
            ),
            rebalance_interval=(
                request.rebalance_interval
            ),
            transaction_cost_rate=(
                request.transaction_cost_rate
            ),
            benchmark_symbol=(
                request.benchmark_symbol
            ),
            min_weight=(
                request.min_weight
            ),
            max_weight=(
                request.max_weight
            ),
            risk_free_rate=(
                request.risk_free_rate
            ),
            observations_per_year=(
                request.observations_per_year
            ),
            confidence_level=(
                request.confidence_level
            ),
        )

        research_response = (
            execute_research_request(
                request=research_request,
                data_source=(
                    cached_data_source
                ),
            )
        )

        results.append(
            StrategyComparisonItem(
                strategy=strategy,
                performance=(
                    research_response.performance
                ),
                trading=(
                    research_response.trading
                ),
                benchmark=(
                    research_response.benchmark
                ),
                final_portfolio_value=(
                    research_response
                    .final_portfolio_value
                ),
                portfolio_value=(
                    research_response
                    .portfolio_value
                ),
            )
        )

    return StrategyComparisonResponse(
        results=results
    )