from datetime import (
    date,
    datetime,
)

import pytest

from quantportfolio.api.models import (
    BenchmarkResponse,
    PerformanceResponse,
    PortfolioValuePoint,
    StrategyComparisonItem,
    StrategyComparisonRequest,
    StrategyComparisonResponse,
    TradingResponse,
)


def _performance() -> PerformanceResponse:
    return PerformanceResponse(
        total_return=0.10,
        annualized_return=0.08,
        annualized_volatility=0.12,
        sharpe_ratio=0.67,
        downside_deviation=0.08,
        sortino_ratio=1.0,
        calmar_ratio=0.50,
        historical_var=0.01,
        historical_cvar=0.02,
        maximum_drawdown=-0.16,
        maximum_drawdown_duration=30,
    )


def _trading() -> TradingResponse:
    return TradingResponse(
        total_turnover=1.2,
        average_turnover=0.05,
        total_transaction_costs=0.0012,
    )


def test_strategy_comparison_request_defaults_to_supported_strategies():
    request = StrategyComparisonRequest(
        symbols=[
            "RELIANCE.NS",
            "TCS.NS",
        ],
        start_date=date(
            2024,
            1,
            1,
        ),
        end_date=date(
            2024,
            12,
            31,
        ),
    )

    assert request.strategies == [
        "equal_weight",
        "minimum_variance",
        "maximum_sharpe",
    ]


def test_strategy_comparison_request_rejects_unknown_strategy():
    with pytest.raises(
        ValueError
    ):
        StrategyComparisonRequest(
            symbols=[
                "RELIANCE.NS",
            ],
            start_date=date(
                2024,
                1,
                1,
            ),
            end_date=date(
                2024,
                12,
                31,
            ),
            strategies=[
                "unsupported",
            ],
        )


def test_strategy_comparison_item_accepts_typed_data():
    item = StrategyComparisonItem(
        strategy="equal_weight",
        performance=_performance(),
        trading=_trading(),
        benchmark=BenchmarkResponse(
            excess_total_return=0.01,
            tracking_error=0.05,
            information_ratio=0.20,
            alpha=0.01,
            beta=0.90,
        ),
        final_portfolio_value=110_000.0,
        portfolio_value=[
            PortfolioValuePoint(
                timestamp=datetime(
                    2024,
                    1,
                    2,
                ),
                value=100_000.0,
            ),
            PortfolioValuePoint(
                timestamp=datetime(
                    2024,
                    1,
                    3,
                ),
                value=101_000.0,
            ),
        ],
    )

    assert (
        item.strategy
        == "equal_weight"
    )

    assert (
        item.final_portfolio_value
        == 110_000.0
    )

    assert (
        len(item.portfolio_value)
        == 2
    )


def test_strategy_comparison_response_accepts_multiple_results():
    response = StrategyComparisonResponse(
        results=[
            StrategyComparisonItem(
                strategy=(
                    "equal_weight"
                ),
                performance=_performance(),
                trading=_trading(),
                benchmark=None,
                final_portfolio_value=(
                    110_000.0
                ),
                portfolio_value=[],
            ),
            StrategyComparisonItem(
                strategy=(
                    "minimum_variance"
                ),
                performance=_performance(),
                trading=_trading(),
                benchmark=None,
                final_portfolio_value=(
                    108_000.0
                ),
                portfolio_value=[],
            ),
        ]
    )

    assert len(
        response.results
    ) == 2