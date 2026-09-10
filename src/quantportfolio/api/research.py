from datetime import datetime, time

from quantportfolio.api.models import (
    BenchmarkResponse,
    BenchmarkReturnPoint,
    PerformanceResponse,
    PortfolioReturnPoint,
    PortfolioValuePoint,
    PortfolioWeightPoint,
    ResearchRequest,
    ResearchResponse,
    RiskContributionResponse,
    TradingResponse,
)

from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.data.sources.base import (
    DataSource,
)
from quantportfolio.research import (
    build_benchmark_table,
    build_performance_table,
    build_risk_decomposition_table,
    build_trading_table,
    run_research_workflow,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)
from quantportfolio.strategy.maximum_sharpe import (
    MaximumSharpeStrategy,
)
from quantportfolio.strategy.minimum_variance import (
    MinimumVarianceStrategy,
)
from quantportfolio.strategy.models import (
    StrategyConfig,
)


def _build_strategy(
    request: ResearchRequest,
):
    strategy_name = (
        request.strategy
        .strip()
        .lower()
    )

    if strategy_name == "equal_weight":
        return EqualWeightStrategy()

    config = StrategyConfig(
        min_weight=request.min_weight,
        max_weight=request.max_weight,
        risk_free_rate=request.risk_free_rate,
        observations_per_year=(
            request.observations_per_year
        ),
    )

    if strategy_name == "minimum_variance":
        return MinimumVarianceStrategy(
            config=config
        )

    if strategy_name == "maximum_sharpe":
        return MaximumSharpeStrategy(
            config=config
        )

    raise ValueError(
        "Unsupported strategy. "
        "Expected one of: equal_weight, "
        "minimum_variance, maximum_sharpe."
    )


def execute_research_request(
    request: ResearchRequest,
    data_source: DataSource,
) -> ResearchResponse:
    """
    Adapt an HTTP research request to the canonical
    QuantPortfolio research workflow.
    """

    strategy = _build_strategy(
        request
    )

    config = BacktestConfig(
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
    )

    start = datetime.combine(
        request.start_date,
        time.min,
    )

    end = datetime.combine(
        request.end_date,
        time.min,
    )

    report = run_research_workflow(
        data_source=data_source,
        symbols=request.symbols,
        start=start,
        end=end,
        config=config,
        strategy=strategy,
        benchmark_symbol=(
            request.benchmark_symbol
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

    performance_table = (
        build_performance_table(
            report
        )
    )

    trading_table = (
        build_trading_table(
            report
        )
    )

    risk_table = (
        build_risk_decomposition_table(
            report
        )
    )

    benchmark_table = (
        build_benchmark_table(
            report
        )
    )

    performance = PerformanceResponse(
        total_return=float(
            performance_table.loc[
                "total_return",
                "value",
            ]
        ),
        annualized_return=float(
            performance_table.loc[
                "annualized_return",
                "value",
            ]
        ),
        annualized_volatility=float(
            performance_table.loc[
                "annualized_volatility",
                "value",
            ]
        ),
        sharpe_ratio=float(
            performance_table.loc[
                "sharpe_ratio",
                "value",
            ]
        ),
        downside_deviation=float(
            performance_table.loc[
                "downside_deviation",
                "value",
            ]
        ),
        sortino_ratio=float(
            performance_table.loc[
                "sortino_ratio",
                "value",
            ]
        ),
        calmar_ratio=float(
            performance_table.loc[
                "calmar_ratio",
                "value",
            ]
        ),
        historical_var=float(
            performance_table.loc[
                "historical_var",
                "value",
            ]
        ),
        historical_cvar=float(
            performance_table.loc[
                "historical_cvar",
                "value",
            ]
        ),
        maximum_drawdown=float(
            performance_table.loc[
                "maximum_drawdown",
                "value",
            ]
        ),
        maximum_drawdown_duration=int(
            performance_table.loc[
                "maximum_drawdown_duration",
                "value",
            ]
        ),
    )

    trading = TradingResponse(
        total_turnover=float(
            trading_table.loc[
                "total_turnover",
                "value",
            ]
        ),
        average_turnover=float(
            trading_table.loc[
                "average_turnover",
                "value",
            ]
        ),
        total_transaction_costs=float(
            trading_table.loc[
                "total_transaction_costs",
                "value",
            ]
        ),
    )

    benchmark = None

    if benchmark_table is not None:
        benchmark = BenchmarkResponse(
            excess_total_return=float(
                benchmark_table.loc[
                    "excess_total_return",
                    "value",
                ]
            ),
            tracking_error=float(
                benchmark_table.loc[
                    "tracking_error",
                    "value",
                ]
            ),
            information_ratio=float(
                benchmark_table.loc[
                    "information_ratio",
                    "value",
                ]
            ),
            alpha=float(
                benchmark_table.loc[
                    "alpha",
                    "value",
                ]
            ),
            beta=float(
                benchmark_table.loc[
                    "beta",
                    "value",
                ]
            ),
        )

    risk_decomposition = None

    if risk_table is not None:
        risk_decomposition = [
            RiskContributionResponse(
                symbol=str(symbol),
                weight=float(
                    row["weight"]
                ),
                marginal_risk_contribution=float(
                    row[
                        "marginal_risk_contribution"
                    ]
                ),
                component_risk_contribution=float(
                    row[
                        "component_risk_contribution"
                    ]
                ),
                percentage_risk_contribution=float(
                    row[
                        "percentage_risk_contribution"
                    ]
                ),
            )
            for symbol, row
            in risk_table.iterrows()
        ]

    final_portfolio_value = float(
        report.research
        .backtest
        .portfolio_value
        .iloc[-1]
    )

    backtest = (
        report.research.backtest
    )

    portfolio_value = [
        PortfolioValuePoint(
            timestamp=(
                timestamp.to_pydatetime()
                if hasattr(
                    timestamp,
                    "to_pydatetime",
                )
                else timestamp
            ),
            value=float(value),
        )
        for timestamp, value
        in backtest.portfolio_value.items()
    ]

    net_portfolio_returns = [
        PortfolioReturnPoint(
            timestamp=(
                timestamp.to_pydatetime()
                if hasattr(
                    timestamp,
                    "to_pydatetime",
                )
                else timestamp
            ),
            value=float(value),
        )
        for timestamp, value
        in (
            backtest
            .net_portfolio_returns
            .items()
        )
    ]

    portfolio_weights = []

    for timestamp, row in (
        backtest
        .portfolio_weights
        .iterrows()
    ):
        weights = {
            str(symbol): float(weight)
            for symbol, weight
            in row.items()
        }

        portfolio_weights.append(
            PortfolioWeightPoint(
                timestamp=(
                    timestamp.to_pydatetime()
                    if hasattr(
                        timestamp,
                        "to_pydatetime",
                    )
                    else timestamp
                ),
                weights=weights,
            )
        )

    benchmark_returns = None

    if (
        report.benchmark_returns
        is not None
    ):
        benchmark_returns = [
            BenchmarkReturnPoint(
                timestamp=(
                    timestamp.to_pydatetime()
                    if hasattr(
                        timestamp,
                        "to_pydatetime",
                    )
                    else timestamp
                ),
                value=float(value),
            )
            for timestamp, value
            in report.benchmark_returns.items()
        ]

    return ResearchResponse(
        performance=performance,
        trading=trading,
        risk_decomposition=(
            risk_decomposition
        ),
        benchmark=benchmark,
        final_portfolio_value=(
            final_portfolio_value
        ),
        portfolio_value=(
            portfolio_value
        ),
        net_portfolio_returns=(
            net_portfolio_returns
        ),
        portfolio_weights=(
            portfolio_weights
        ),
        benchmark_returns=benchmark_returns,
    )