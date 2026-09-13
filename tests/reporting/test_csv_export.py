from datetime import datetime

import pytest

from quantportfolio.api.models import (
    PerformanceResponse,
    PortfolioReturnPoint,
    PortfolioValuePoint,
    PortfolioWeightPoint,
    ResearchResponse,
    StrategyComparisonItem,
    StrategyComparisonResponse,
    TradingResponse,
)
from quantportfolio.reporting.csv import (
    build_research_csv,
)


def _research() -> ResearchResponse:
    performance = PerformanceResponse(
        total_return=0.10,
        annualized_return=0.08,
        annualized_volatility=0.12,
        sharpe_ratio=0.67,
        downside_deviation=0.08,
        sortino_ratio=1.0,
        calmar_ratio=0.5,
        historical_var=0.01,
        historical_cvar=0.02,
        maximum_drawdown=-0.16,
        maximum_drawdown_duration=30,
    )

    trading = TradingResponse(
        total_turnover=1.2,
        average_turnover=0.05,
        total_transaction_costs=0.0012,
    )

    return ResearchResponse(
        performance=performance,
        trading=trading,
        risk_decomposition=None,
        benchmark=None,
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
        ],
        net_portfolio_returns=[
            PortfolioReturnPoint(
                timestamp=datetime(
                    2024,
                    1,
                    3,
                ),
                value=0.01,
            ),
        ],
        portfolio_weights=[
            PortfolioWeightPoint(
                timestamp=datetime(
                    2024,
                    1,
                    2,
                ),
                weights={
                    "AAA": 0.6,
                    "BBB": 0.4,
                },
            ),
        ],
        benchmark_returns=None,
    )


def _comparison() -> StrategyComparisonResponse:
    research = _research()

    return StrategyComparisonResponse(
        results=[
            StrategyComparisonItem(
                strategy="equal_weight",
                performance=(
                    research.performance
                ),
                trading=research.trading,
                benchmark=None,
                final_portfolio_value=(
                    research
                    .final_portfolio_value
                ),
                portfolio_value=(
                    research
                    .portfolio_value
                ),
            ),
        ]
    )


def test_build_portfolio_value_csv():
    result = build_research_csv(
        research=_research(),
        kind="portfolio_value",
    )

    text = result.decode(
        "utf-8"
    )

    assert (
        "timestamp,portfolio_value"
        in text
    )

    assert "100000.0" in text


def test_build_portfolio_weights_csv():
    result = build_research_csv(
        research=_research(),
        kind="portfolio_weights",
    )

    text = result.decode(
        "utf-8"
    )

    assert "AAA" in text
    assert "BBB" in text


def test_build_strategy_comparison_csv():
    result = build_research_csv(
        research=_research(),
        comparison=_comparison(),
        kind="strategy_comparison",
    )

    text = result.decode(
        "utf-8"
    )

    assert "equal_weight" in text
    assert "sharpe_ratio" in text


def test_strategy_comparison_csv_requires_comparison():
    with pytest.raises(
        ValueError,
        match="comparison is required",
    ):
        build_research_csv(
            research=_research(),
            kind="strategy_comparison",
        )