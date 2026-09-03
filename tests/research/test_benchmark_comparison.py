import pandas as pd
import pytest

from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.research.benchmark import (
    compare_with_benchmark,
)
from quantportfolio.research.evaluate import (
    evaluate_backtest,
)
from quantportfolio.research.models import (
    BenchmarkComparisonResult,
    ResearchResult,
)
from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)
from quantportfolio.backtesting.engine import (
    run_backtest,
)
from quantportfolio.analytics.performance import (
    calculate_annualized_return,
)


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=12,
        freq="B",
    )

    aapl_returns = [
        0.010,
        -0.005,
        0.012,
        0.004,
        -0.008,
        0.015,
        0.006,
        -0.003,
        0.011,
        0.002,
        -0.006,
        0.013,
    ]

    msft_returns = [
        0.007,
        0.011,
        -0.004,
        0.009,
        0.003,
        -0.002,
        0.014,
        0.005,
        -0.007,
        0.010,
        0.001,
        0.008,
    ]

    rows = []

    for timestamp, aapl_return, msft_return in zip(
        timestamps,
        aapl_returns,
        msft_returns,
    ):
        rows.extend(
            [
                {
                    "timestamp": timestamp,
                    "symbol": "AAPL",
                    "return": aapl_return,
                },
                {
                    "timestamp": timestamp,
                    "symbol": "MSFT",
                    "return": msft_return,
                },
            ]
        )

    return ReturnData(
        frame=pd.DataFrame(rows)
    )


def _build_research_result() -> ResearchResult:
    config = BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=5,
        rebalance_interval=2,
        transaction_cost_rate=0.0,
    )

    backtest = run_backtest(
        return_data=_build_return_data(),
        config=config,
        strategy=EqualWeightStrategy(),
    )

    return evaluate_backtest(
        backtest
    )


def _build_benchmark_returns(
    index: pd.DatetimeIndex,
) -> pd.Series:
    values = [
        0.004,
        0.006,
        -0.003,
        0.005,
        0.002,
        0.004,
        -0.002,
        0.006,
        0.003,
        0.001,
        0.005,
        -0.001,
    ]

    return pd.Series(
        values[:len(index)],
        index=index,
        name="benchmark_return",
        dtype=float,
    )


def test_compare_with_benchmark_returns_structured_result():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert isinstance(
        result,
        BenchmarkComparisonResult,
    )


def test_compare_with_benchmark_calculates_portfolio_performance():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert isinstance(
        result.portfolio_performance.total_return,
        float,
    )

    assert isinstance(
        result.portfolio_performance
        .annualized_return,
        float,
    )

    assert isinstance(
        result.portfolio_performance
        .annualized_volatility,
        float,
    )

    assert isinstance(
        result.portfolio_performance.sharpe_ratio,
        float,
    )

    assert isinstance(
        result.portfolio_performance
        .maximum_drawdown,
        float,
    )


def test_compare_with_benchmark_calculates_benchmark_performance():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert isinstance(
        result.benchmark_performance.total_return,
        float,
    )

    assert isinstance(
        result.benchmark_performance
        .annualized_return,
        float,
    )

    assert isinstance(
        result.benchmark_performance
        .annualized_volatility,
        float,
    )

    assert isinstance(
        result.benchmark_performance.sharpe_ratio,
        float,
    )

    assert isinstance(
        result.benchmark_performance
        .maximum_drawdown,
        float,
    )


def test_excess_total_return_matches_difference_between_portfolio_and_benchmark():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    expected = (
        result.portfolio_performance
        .total_return
        - result.benchmark_performance
        .total_return
    )

    assert result.excess_total_return == pytest.approx(
        expected
    )


def test_compare_with_benchmark_calculates_tracking_error():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert result.tracking_error > 0.0


def test_compare_with_benchmark_calculates_information_ratio():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert isinstance(
        result.information_ratio,
        float,
    )


def test_compare_with_benchmark_uses_only_common_timestamps():
    research = _build_research_result()

    portfolio_returns = (
        research.backtest
        .portfolio_returns
    )

    benchmark_index = (
        portfolio_returns.index[1:]
    )

    benchmark = _build_benchmark_returns(
        benchmark_index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    expected_portfolio_total = float(
        (
            1.0
            + portfolio_returns.reindex(
                benchmark_index
            )
        ).prod()
        - 1.0
    )

    assert (
        result.portfolio_performance.total_return
        == pytest.approx(
            expected_portfolio_total
        )
    )


def test_compare_with_benchmark_accepts_custom_risk_free_rate():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    zero_rate = compare_with_benchmark(
        research,
        benchmark,
        risk_free_rate=0.0,
    )

    higher_rate = compare_with_benchmark(
        research,
        benchmark,
        risk_free_rate=0.05,
    )

    assert (
        higher_rate.portfolio_performance
        .sharpe_ratio
        < zero_rate.portfolio_performance
        .sharpe_ratio
    )

    assert (
        higher_rate.benchmark_performance
        .sharpe_ratio
        < zero_rate.benchmark_performance
        .sharpe_ratio
    )


def test_compare_with_benchmark_accepts_custom_frequency():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    daily = compare_with_benchmark(
        research,
        benchmark,
        observations_per_year=252,
    )

    monthly = compare_with_benchmark(
        research,
        benchmark,
        observations_per_year=12,
    )

    assert (
        daily.portfolio_performance
        .annualized_volatility
        != pytest.approx(
            monthly.portfolio_performance
            .annualized_volatility
        )
    )

    assert (
        daily.tracking_error
        != pytest.approx(
            monthly.tracking_error
        )
    )


def test_compare_with_benchmark_rejects_invalid_research_result():
    research = object()

    benchmark = pd.Series(
        [0.01, 0.02],
        index=pd.date_range(
            "2024-01-01",
            periods=2,
            freq="B",
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Research result must be a ResearchResult",
    ):
        compare_with_benchmark(
            research,
            benchmark,
        )


def test_compare_with_benchmark_rejects_no_timestamp_overlap():
    research = _build_research_result()

    benchmark = pd.Series(
        [0.01, 0.02],
        index=pd.date_range(
            "2030-01-01",
            periods=2,
            freq="B",
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="overlapping timestamps",
    ):
        compare_with_benchmark(
            research,
            benchmark,
        )


def test_compare_with_benchmark_rejects_single_overlapping_observation():
    research = _build_research_result()

    timestamp = (
        research.backtest
        .portfolio_returns.index[0]
    )

    benchmark = pd.Series(
        [0.01],
        index=pd.DatetimeIndex(
            [timestamp]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="at least two overlapping observations",
    ):
        compare_with_benchmark(
            research,
            benchmark,
        )

def test_compare_with_benchmark_calculates_beta():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest.portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert isinstance(
        result.beta,
        float,
    )


def test_compare_with_benchmark_calculates_alpha():
    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest.portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
    )

    assert isinstance(
        result.alpha,
        float,
    )

def test_benchmark_comparison_respects_custom_observations_per_year():
    observations_per_year = 12

    research = _build_research_result()

    benchmark = _build_benchmark_returns(
        research.backtest
        .portfolio_returns.index
    )

    result = compare_with_benchmark(
        research,
        benchmark,
        observations_per_year=(
            observations_per_year
        ),
    )

    aligned_portfolio_returns = (
        research.backtest
        .net_portfolio_returns
        .reindex(
            benchmark.index
        )
    )

    aligned_benchmark_returns = (
        benchmark.reindex(
            aligned_portfolio_returns.index
        )
    )

    expected_portfolio_return = (
        calculate_annualized_return(
            aligned_portfolio_returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    expected_benchmark_return = (
        calculate_annualized_return(
            aligned_benchmark_returns,
            observations_per_year=(
                observations_per_year
            ),
        )
    )

    assert (
        result.portfolio_performance
        .annualized_return
        == pytest.approx(
            expected_portfolio_return
        )
    )

    assert (
        result.benchmark_performance
        .annualized_return
        == pytest.approx(
            expected_benchmark_return
        )
    )