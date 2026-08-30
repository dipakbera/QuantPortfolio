from datetime import datetime

from quantportfolio.backtesting.engine import (
    run_backtest,
)
from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.data.benchmark import (
    load_benchmark_returns,
)
from quantportfolio.data.sources.yahoo import (
    YahooDataSource,
)
from quantportfolio.research.benchmark import (
    compare_with_benchmark,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)
from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.returns.simple import (
    calculate_simple_returns,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)


def main() -> None:
    """
    Run a real-data NSE portfolio backtest and compare it with
    the NIFTY 50 benchmark.

    Portfolio:
        RELIANCE.NS
        TCS.NS

    Strategy:
        Equal weight

    Benchmark:
        NIFTY 50 (^NSEI)
    """

    start = datetime(
        2024,
        1,
        1,
    )

    end = datetime(
        2025,
        1,
        1,
    )

    portfolio_symbols = [
        "RELIANCE.NS",
        "TCS.NS",
    ]

    benchmark_symbol = "^NSEI"

    data_source = YahooDataSource()

    print(
        "Downloading portfolio market data..."
    )

    market_data = data_source.get_daily_data(
        symbols=portfolio_symbols,
        start=start,
        end=end,
    )

    print(
        f"Market observations: "
        f"{len(market_data.frame)}"
    )

    return_data_with_initial_nan = (
        calculate_simple_returns(
            market_data
        )
    )

    # A close-to-close return cannot be calculated for the
    # first price observation of each symbol. Remove only those
    # undefined return rows before passing data to strategies.
    clean_return_frame = (
        return_data_with_initial_nan
        .frame
        .dropna(
            subset=["return"]
        )
        .copy()
        .reset_index(drop=True)
    )

    return_data = ReturnData(
        frame=clean_return_frame
    )

    print(
        f"Usable return observations: "
        f"{len(return_data.frame)}"
    )

    print()

    print(
        "Return observations by symbol:"
    )

    print(
        return_data.frame
        .groupby("symbol")
        .size()
    )

    config = BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=60,
        rebalance_interval=21,
        transaction_cost_rate=0.001,
    )

    strategy = EqualWeightStrategy()

    print()
    print(
        "Running portfolio backtest..."
    )

    backtest_result = run_backtest(
        return_data=return_data,
        config=config,
        strategy=strategy,
    )

    research_result = evaluate_backtest(
        backtest_result,
        risk_free_rate=0.0,
        observations_per_year=252,
    )

    print(
        "Downloading NIFTY 50 benchmark..."
    )

    benchmark_returns = (
        load_benchmark_returns(
            data_source=data_source,
            symbol=benchmark_symbol,
            start=start,
            end=end,
        )
    )

    comparison = compare_with_benchmark(
        research_result=research_result,
        benchmark_returns=benchmark_returns,
        risk_free_rate=0.0,
        observations_per_year=252,
    )

    print()
    print(
        "=" * 60
    )
    print(
        "NSE PORTFOLIO VS NIFTY 50"
    )
    print(
        "=" * 60
    )

    print()
    print(
        "Portfolio:"
    )

    for symbol in portfolio_symbols:
        print(
            f"  {symbol}"
        )

    print()
    print(
        "Strategy: Equal Weight"
    )

    print(
        f"Benchmark: "
        f"{benchmark_symbol} (NIFTY 50)"
    )

    print()
    print(
        "--- Portfolio Performance ---"
    )

    portfolio = (
        comparison.portfolio_performance
    )

    print(
        f"Total return:          "
        f"{portfolio.total_return:.2%}"
    )

    print(
        f"Annualized return:     "
        f"{portfolio.annualized_return:.2%}"
    )

    print(
        f"Annualized volatility: "
        f"{portfolio.annualized_volatility:.2%}"
    )

    print(
        f"Sharpe ratio:          "
        f"{portfolio.sharpe_ratio:.4f}"
    )

    print(
        f"Maximum drawdown:       "
        f"{portfolio.maximum_drawdown:.2%}"
    )

    print()
    print(
        "--- NIFTY 50 Performance ---"
    )

    benchmark = (
        comparison.benchmark_performance
    )

    print(
        f"Total return:          "
        f"{benchmark.total_return:.2%}"
    )

    print(
        f"Annualized return:     "
        f"{benchmark.annualized_return:.2%}"
    )

    print(
        f"Annualized volatility: "
        f"{benchmark.annualized_volatility:.2%}"
    )

    print(
        f"Sharpe ratio:          "
        f"{benchmark.sharpe_ratio:.4f}"
    )

    print(
        f"Maximum drawdown:       "
        f"{benchmark.maximum_drawdown:.2%}"
    )

    print()
    print(
        "--- Relative Performance ---"
    )

    print(
        f"Excess total return:   "
        f"{comparison.excess_total_return:.2%}"
    )

    print(
        f"Tracking error:        "
        f"{comparison.tracking_error:.2%}"
    )

    print(
        f"Information ratio:     "
        f"{comparison.information_ratio:.4f}"
    )

    print(
        f"Beta:                  "
        f"{comparison.beta:.4f}"
    )

    print(
        f"Alpha:                 "
        f"{comparison.alpha:.2%}"
    )

    print()
    print(
        "--- Trading Activity ---"
    )

    print(
        f"Total turnover:        "
        f"{research_result.trading.total_turnover:.4f}"
    )

    print(
        f"Average turnover:      "
        f"{research_result.trading.average_turnover:.4f}"
    )

    print(
        f"Transaction costs:     "
        f"{research_result.trading.total_transaction_costs:.4f}"
    )

    print()
    print(
        "--- Backtest ---"
    )

    print(
        f"Rebalances:            "
        f"{len(backtest_result.portfolio_weights)}"
    )

    print(
        f"Return observations:   "
        f"{len(backtest_result.portfolio_returns)}"
    )

    print(
        f"Final portfolio value: "
        f"₹{backtest_result.portfolio_value.iloc[-1]:,.2f}"
    )

    print()
    print(
        "Final portfolio weights:"
    )

    print(
        backtest_result
        .portfolio_weights
        .iloc[-1]
    )


if __name__ == "__main__":
    main()