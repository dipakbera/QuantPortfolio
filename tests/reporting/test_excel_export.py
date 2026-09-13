from datetime import datetime
from io import BytesIO
from zipfile import ZipFile

import pandas as pd

from quantportfolio.api.models import (
    BenchmarkResponse,
    PerformanceResponse,
    PortfolioReturnPoint,
    PortfolioValuePoint,
    PortfolioWeightPoint,
    ResearchResponse,
    RiskContributionResponse,
    StrategyComparisonItem,
    StrategyComparisonResponse,
    TradingResponse,
)
from quantportfolio.reporting.excel import (
    build_research_excel,
)


def _build_research_response() -> ResearchResponse:
    performance = PerformanceResponse(
        total_return=0.10,
        annualized_return=0.08,
        annualized_volatility=0.12,
        sharpe_ratio=0.67,
        downside_deviation=0.08,
        sortino_ratio=1.00,
        calmar_ratio=0.50,
        historical_var=0.01,
        historical_cvar=0.02,
        maximum_drawdown=-0.16,
        maximum_drawdown_duration=30,
    )

    trading = TradingResponse(
        total_turnover=1.20,
        average_turnover=0.05,
        total_transaction_costs=0.0012,
    )

    benchmark = BenchmarkResponse(
        excess_total_return=0.01,
        tracking_error=0.05,
        information_ratio=0.20,
        alpha=0.01,
        beta=0.90,
    )

    return ResearchResponse(
        performance=performance,
        trading=trading,
        risk_decomposition=[
            RiskContributionResponse(
                symbol="AAA",
                weight=0.60,
                marginal_risk_contribution=0.10,
                component_risk_contribution=0.06,
                percentage_risk_contribution=0.55,
            ),
            RiskContributionResponse(
                symbol="BBB",
                weight=0.40,
                marginal_risk_contribution=0.12,
                component_risk_contribution=0.048,
                percentage_risk_contribution=0.45,
            ),
        ],
        benchmark=benchmark,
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
                    "AAA": 0.60,
                    "BBB": 0.40,
                },
            ),
        ],
        benchmark_returns=None,
    )


def _build_strategy_comparison() -> StrategyComparisonResponse:
    research = _build_research_response()

    return StrategyComparisonResponse(
        results=[
            StrategyComparisonItem(
                strategy="equal_weight",
                performance=research.performance,
                trading=research.trading,
                benchmark=research.benchmark,
                final_portfolio_value=(
                    research.final_portfolio_value
                ),
                portfolio_value=(
                    research.portfolio_value
                ),
            ),
            StrategyComparisonItem(
                strategy="minimum_variance",
                performance=research.performance,
                trading=research.trading,
                benchmark=research.benchmark,
                final_portfolio_value=108_000.0,
                portfolio_value=(
                    research.portfolio_value
                ),
            ),
        ]
    )


def test_excel_export_accepts_timezone_aware_timestamps():
    research = _build_research_response()

    research = research.model_copy(
        update={
            "portfolio_value": [
                research.portfolio_value[0].model_copy(
                    update={
                        "timestamp": pd.Timestamp(
                            "2026-01-05",
                            tz="UTC",
                        )
                    }
                )
            ],
        }
    )

    result = build_research_excel(
        research=research,
    )

    assert isinstance(
        result,
        bytes,
    )

    assert len(result) > 0


def test_build_research_excel_returns_xlsx_bytes():
    workbook = build_research_excel(
        research=_build_research_response(),
    )

    assert isinstance(
        workbook,
        bytes,
    )

    assert workbook[:2] == b"PK"


def test_build_research_excel_contains_expected_sheets():
    workbook = build_research_excel(
        research=_build_research_response(),
        comparison=(
            _build_strategy_comparison()
        ),
    )

    with ZipFile(
        BytesIO(workbook)
    ) as archive:
        workbook_xml = (
            archive.read(
                "xl/workbook.xml"
            ).decode(
                "utf-8"
            )
        )

    for sheet_name in [
        "Summary",
        "Performance",
        "Trading",
        "Risk Decomposition",
        "Benchmark",
        "Portfolio Value",
        "Net Returns",
        "Portfolio Weights",
        "Strategy Comparison",
    ]:
        assert (
            f'name="{sheet_name}"'
            in workbook_xml
        )


def test_build_research_excel_omits_comparison_sheet_when_not_supplied():
    workbook = build_research_excel(
        research=_build_research_response(),
    )

    with ZipFile(
        BytesIO(workbook)
    ) as archive:
        workbook_xml = (
            archive.read(
                "xl/workbook.xml"
            ).decode(
                "utf-8"
            )
        )

    assert (
        'name="Strategy Comparison"'
        not in workbook_xml
    )