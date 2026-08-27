import pandas as pd
import pytest

from quantportfolio.backtesting.engine import (
    run_backtest,
)
from quantportfolio.backtesting.models import (
    BacktestConfig,
)
from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.equal_weight import (
    EqualWeightStrategy,
)
from quantportfolio.strategy.maximum_sharpe import (
    MaximumSharpeStrategy,
)
from quantportfolio.strategy.mean_return import (
    MeanReturnStrategy,
)
from quantportfolio.strategy.minimum_variance import (
    MinimumVarianceStrategy,
)


def _build_return_data() -> ReturnData:
    """
    Build complete multi-asset return data suitable for all
    portfolio strategies.

    The return paths deliberately differ so that covariance
    estimation and Sharpe optimization are meaningful.
    """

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


def _build_config() -> BacktestConfig:
    return BacktestConfig(
        initial_capital=100_000.0,
        lookback_observations=5,
        rebalance_interval=2,
        transaction_cost_rate=0.001,
    )


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_run_backtest_accepts_portfolio_strategy_objects(
    strategy,
):
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=strategy,
    )

    assert isinstance(
        result,
        BacktestResult,
    )


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_strategy_backtest_produces_fully_invested_weights(
    strategy,
):
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=strategy,
    )

    weight_sums = (
        result.portfolio_weights.sum(axis=1)
    )

    assert weight_sums.tolist() == pytest.approx(
        [1.0] * len(weight_sums),
        abs=1e-8,
    )


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_strategy_backtest_preserves_symbol_alignment(
    strategy,
):
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=strategy,
    )

    assert list(
        result.portfolio_weights.columns
    ) == [
        "AAPL",
        "MSFT",
    ]


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_strategy_backtest_produces_finite_weights(
    strategy,
):
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=strategy,
    )

    assert (
        result.portfolio_weights
        .notna()
        .all()
        .all()
    )


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_strategy_backtest_produces_portfolio_returns(
    strategy,
):
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=strategy,
    )

    assert not result.portfolio_returns.empty

    assert (
        result.portfolio_returns
        .notna()
        .all()
    )

    assert (
        result.portfolio_returns
        .index
        .is_monotonic_increasing
    )

    assert not (
        result.portfolio_returns
        .index
        .has_duplicates
    )


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_strategy_backtest_produces_portfolio_value(
    strategy,
):
    config = _build_config()

    result = run_backtest(
        return_data=_build_return_data(),
        config=config,
        strategy=strategy,
    )

    assert not result.portfolio_value.empty

    assert (
        result.portfolio_value
        .notna()
        .all()
    )

    assert (
        result.portfolio_value > 0.0
    ).all()


@pytest.mark.parametrize(
    "strategy",
    [
        EqualWeightStrategy(),
        MeanReturnStrategy(),
        MinimumVarianceStrategy(),
        MaximumSharpeStrategy(),
    ],
    ids=[
        "equal-weight",
        "mean-return",
        "minimum-variance",
        "maximum-sharpe",
    ],
)
def test_strategy_backtest_aligns_rebalance_outputs(
    strategy,
):
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=strategy,
    )

    pd.testing.assert_index_equal(
        result.portfolio_weights.index,
        result.turnover.index,
    )

    pd.testing.assert_index_equal(
        result.portfolio_weights.index,
        result.transaction_costs.index,
    )


def test_equal_weight_strategy_remains_equal_across_backtest():
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    expected = pd.DataFrame(
        0.5,
        index=result.portfolio_weights.index,
        columns=[
            "AAPL",
            "MSFT",
        ],
    )

    expected.index.name = "timestamp"

    pd.testing.assert_frame_equal(
        result.portfolio_weights,
        expected,
    )


def test_initial_strategy_formation_generates_turnover():
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    assert result.turnover.iloc[0] == pytest.approx(
        1.0
    )


def test_equal_weight_strategy_has_zero_subsequent_turnover():
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    subsequent_turnover = (
        result.turnover.iloc[1:]
    )

    assert subsequent_turnover.tolist() == pytest.approx(
        [0.0] * len(subsequent_turnover),
        abs=1e-12,
    )


def test_initial_transaction_cost_reflects_strategy_formation():
    config = _build_config()

    result = run_backtest(
        return_data=_build_return_data(),
        config=config,
        strategy=EqualWeightStrategy(),
    )

    assert (
        result.transaction_costs.iloc[0]
        == pytest.approx(
            config.transaction_cost_rate
        )
    )


def test_equal_weight_strategy_has_zero_subsequent_transaction_costs():
    result = run_backtest(
        return_data=_build_return_data(),
        config=_build_config(),
        strategy=EqualWeightStrategy(),
    )

    subsequent_costs = (
        result.transaction_costs.iloc[1:]
    )

    assert subsequent_costs.tolist() == pytest.approx(
        [0.0] * len(subsequent_costs),
        abs=1e-12,
    )