from datetime import datetime

from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.data.sources.yahoo import (
    YahooDataSource,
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


def main() -> None:
    data_source = YahooDataSource()

    config = BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=60,
        rebalance_interval=21,
        transaction_cost_rate=0.001,
    )

    report = run_research_workflow(
        data_source=data_source,
        symbols=[
            "RELIANCE.NS",
            "TCS.NS",
            "INFY.NS",
            "HDFCBANK.NS",
        ],
        start=datetime(2023, 1, 1),
        end=datetime(2026, 1, 1),
        config=config,
        strategy=EqualWeightStrategy(),
        benchmark_symbol="^NSEI",
        observations_per_year=252,
    )

    print("\nPERFORMANCE")
    print(
        build_performance_table(report)
    )

    print("\nTRADING")
    print(
        build_trading_table(report)
    )

    print("\nRISK DECOMPOSITION")
    print(
        build_risk_decomposition_table(report)
    )

    print("\nBENCHMARK")
    print(
        build_benchmark_table(report)
    )

    print("\nFINAL PORTFOLIO VALUE")
    print(
        report.research
        .backtest
        .portfolio_value
        .iloc[-1]
    )


if __name__ == "__main__":
    main()