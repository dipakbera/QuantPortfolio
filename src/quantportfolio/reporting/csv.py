from io import StringIO
from typing import Literal

import pandas as pd

from quantportfolio.api.models import (
    ResearchResponse,
    StrategyComparisonResponse,
)


CsvExportKind = Literal[
    "portfolio_value",
    "net_returns",
    "portfolio_weights",
    "strategy_comparison",
]


def build_research_csv(
    research: ResearchResponse,
    kind: CsvExportKind,
    comparison: StrategyComparisonResponse | None = None,
) -> bytes:
    if kind == "portfolio_value":
        frame = pd.DataFrame(
            [
                {
                    "timestamp": point.timestamp,
                    "portfolio_value": point.value,
                }
                for point in research.portfolio_value
            ]
        )

    elif kind == "net_returns":
        frame = pd.DataFrame(
            [
                {
                    "timestamp": point.timestamp,
                    "net_return": point.value,
                }
                for point in research.net_portfolio_returns
            ]
        )

    elif kind == "portfolio_weights":
        rows = []

        for point in research.portfolio_weights:
            row = {
                "timestamp": point.timestamp,
            }

            row.update(
                point.weights
            )

            rows.append(
                row
            )

        frame = pd.DataFrame(
            rows
        )

    elif kind == "strategy_comparison":
        if comparison is None:
            raise ValueError(
                "comparison is required for "
                "strategy_comparison export."
            )

        rows = []

        for item in comparison.results:
            performance = (
                item.performance
            )

            rows.append(
                {
                    "strategy": (
                        item.strategy
                    ),
                    "final_portfolio_value": (
                        item.final_portfolio_value
                    ),
                    "total_return": (
                        performance.total_return
                    ),
                    "annualized_return": (
                        performance.annualized_return
                    ),
                    "annualized_volatility": (
                        performance
                        .annualized_volatility
                    ),
                    "sharpe_ratio": (
                        performance.sharpe_ratio
                    ),
                    "sortino_ratio": (
                        performance.sortino_ratio
                    ),
                    "calmar_ratio": (
                        performance.calmar_ratio
                    ),
                    "maximum_drawdown": (
                        performance.maximum_drawdown
                    ),
                }
            )

        frame = pd.DataFrame(
            rows
        )

    else:
        raise ValueError(
            f"Unsupported CSV export kind: {kind}"
        )

    output = StringIO()

    frame.to_csv(
        output,
        index=False,
    )

    return output.getvalue().encode(
        "utf-8"
    )