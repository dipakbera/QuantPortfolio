import pandas as pd
import pytest

from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.research.comparison import (
    compare_strategies,
)
from quantportfolio.research.models import (
    ResearchResult,
    StrategyComparisonResult,
)
from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)
from quantportfolio.strategy.mean_return import (
    MeanReturnStrategy,
)
from quantportfolio.strategy.minimum_variance import (
    MinimumVarianceStrategy,
)


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=20,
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
        0.005,
        -0.002,
        0.009,
        0.004,
        -0.003,
        0.011,
        0.006,
        0.002,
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
        0.004,
        0.006,
        -0.003,
        0.012,
        0.005,
        -0.001,
        0.009,
        0.003,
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


def _build_config() -> BacktestConfig:
    return BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=5,
        rebalance_interval=3,
        transaction_cost_rate=0.001,
    )


def _build_strategies():
    return {
        "equal_weight": EqualWeightStrategy(),
        "mean_return": MeanReturnStrategy(),
        "minimum_variance": MinimumVarianceStrategy(),
    }


def test_compare_strategies_returns_strategy_comparison_result():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=_build_strategies(),
    )

    assert isinstance(
        result,
        StrategyComparisonResult,
    )


def test_compare_strategies_returns_research_result_for_each_strategy():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=_build_strategies(),
    )

    assert list(result.results) == [
        "equal_weight",
        "mean_return",
        "minimum_variance",
    ]

    assert all(
        isinstance(
            research_result,
            ResearchResult,
        )
        for research_result
        in result.results.values()
    )


def test_compare_strategies_preserves_strategy_order():
    strategies = {
        "minimum_variance": MinimumVarianceStrategy(),
        "equal_weight": EqualWeightStrategy(),
        "mean_return": MeanReturnStrategy(),
    }

    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=strategies,
    )

    assert list(result.comparison.index) == [
        "minimum_variance",
        "equal_weight",
        "mean_return",
    ]


def test_comparison_table_contains_expected_columns():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=_build_strategies(),
    )

    assert list(result.comparison.columns) == [
        "total_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "maximum_drawdown",
        "total_turnover",
        "average_turnover",
        "total_transaction_costs",
    ]


def test_comparison_table_uses_strategy_name_as_index():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=_build_strategies(),
    )

    assert result.comparison.index.name == (
        "strategy"
    )


def test_comparison_metrics_match_individual_research_results():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=_build_strategies(),
    )

    for strategy_name, research in (
        result.results.items()
    ):
        row = result.comparison.loc[
            strategy_name
        ]

        assert row["total_return"] == pytest.approx(
            research.performance.total_return
        )

        assert (
            row["annualized_return"]
            == pytest.approx(
                research.performance
                .annualized_return
            )
        )

        assert (
            row["annualized_volatility"]
            == pytest.approx(
                research.performance
                .annualized_volatility
            )
        )

        assert row["sharpe_ratio"] == pytest.approx(
            research.performance.sharpe_ratio
        )

        assert (
            row["maximum_drawdown"]
            == pytest.approx(
                research.performance
                .maximum_drawdown
            )
        )

        assert row["total_turnover"] == pytest.approx(
            research.trading.total_turnover
        )

        assert (
            row["average_turnover"]
            == pytest.approx(
                research.trading.average_turnover
            )
        )

        assert (
            row["total_transaction_costs"]
            == pytest.approx(
                research.trading
                .total_transaction_costs
            )
        )


def test_compare_strategies_uses_same_backtest_configuration():
    config = _build_config()

    result = compare_strategies(
        return_data=_build_return_data(),
        config=config,
        strategies={
            "equal_weight": EqualWeightStrategy(),
            "mean_return": MeanReturnStrategy(),
        },
    )

    for research in result.results.values():
        assert (
            research.backtest.portfolio_value.iloc[0]
            > 0.0
        )

        assert (
            research.backtest.transaction_costs.iloc[0]
            == pytest.approx(
                config.transaction_cost_rate
            )
        )


def test_compare_strategies_accepts_single_strategy():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies={
            "equal_weight": EqualWeightStrategy(),
        },
    )

    assert list(result.results) == [
        "equal_weight"
    ]

    assert list(result.comparison.index) == [
        "equal_weight"
    ]


def test_compare_strategies_rejects_empty_strategy_mapping():
    with pytest.raises(
        ValueError,
        match="At least one strategy is required",
    ):
        compare_strategies(
            return_data=_build_return_data(),
            config=_build_config(),
            strategies={},
        )


def test_compare_strategies_rejects_non_mapping_strategies():
    with pytest.raises(
        ValueError,
        match="Strategies must be a mapping",
    ):
        compare_strategies(
            return_data=_build_return_data(),
            config=_build_config(),
            strategies=[
                EqualWeightStrategy(),
            ],
        )


def test_compare_strategies_rejects_empty_strategy_name():
    with pytest.raises(
        ValueError,
        match="non-empty strings",
    ):
        compare_strategies(
            return_data=_build_return_data(),
            config=_build_config(),
            strategies={
                "": EqualWeightStrategy(),
            },
        )


def test_compare_strategies_rejects_non_callable_strategy():
    with pytest.raises(
        ValueError,
        match="must be callable",
    ):
        compare_strategies(
            return_data=_build_return_data(),
            config=_build_config(),
            strategies={
                "invalid": object(),
            },
        )


def test_comparison_table_contains_no_missing_metrics():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies=_build_strategies(),
    )

    assert (
        result.comparison
        .notna()
        .all()
        .all()
    )


def test_compare_strategies_includes_risk_decomposition():
    result = compare_strategies(
        return_data=_build_return_data(),
        config=_build_config(),
        strategies={
            "equal_weight": EqualWeightStrategy(),
        },
    )

    research = result.results[
        "equal_weight"
    ]

    assert research.risk_decomposition is not None