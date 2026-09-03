import pandas as pd

from quantportfolio.research.models import (
    ResearchReport,
)


def build_performance_table(
    report: ResearchReport,
) -> pd.DataFrame:
    """
    Build a presentation-ready table of portfolio
    performance and risk metrics.
    """

    performance = (
        report.research.performance
    )

    rows = [
        (
            "total_return",
            performance.total_return,
        ),
        (
            "annualized_return",
            performance.annualized_return,
        ),
        (
            "annualized_volatility",
            performance.annualized_volatility,
        ),
        (
            "sharpe_ratio",
            performance.sharpe_ratio,
        ),
        (
            "downside_deviation",
            performance.downside_deviation,
        ),
        (
            "sortino_ratio",
            performance.sortino_ratio,
        ),
        (
            "calmar_ratio",
            performance.calmar_ratio,
        ),
        (
            "historical_var",
            performance.historical_var,
        ),
        (
            "historical_cvar",
            performance.historical_cvar,
        ),
        (
            "maximum_drawdown",
            performance.maximum_drawdown,
        ),
        (
            "maximum_drawdown_duration",
            performance.maximum_drawdown_duration,
        ),
    ]

    return pd.DataFrame(
        rows,
        columns=[
            "metric",
            "value",
        ],
    ).set_index("metric")


def build_trading_table(
    report: ResearchReport,
) -> pd.DataFrame:
    """
    Build a presentation-ready table of trading metrics.
    """

    trading = (
        report.research.trading
    )

    rows = [
        (
            "total_turnover",
            trading.total_turnover,
        ),
        (
            "average_turnover",
            trading.average_turnover,
        ),
        (
            "total_transaction_costs",
            trading.total_transaction_costs,
        ),
    ]

    return pd.DataFrame(
        rows,
        columns=[
            "metric",
            "value",
        ],
    ).set_index("metric")


def build_risk_decomposition_table(
    report: ResearchReport,
) -> pd.DataFrame | None:
    """
    Return a copy of the asset-level risk-decomposition table.
    """

    risk = (
        report.research
        .risk_decomposition
    )

    if risk is None:
        return None

    return risk.table.copy()


def build_benchmark_table(
    report: ResearchReport,
) -> pd.DataFrame | None:
    """
    Build benchmark-relative portfolio metrics.
    """

    benchmark = report.benchmark

    if benchmark is None:
        return None

    rows = [
        (
            "excess_total_return",
            benchmark.excess_total_return,
        ),
        (
            "tracking_error",
            benchmark.tracking_error,
        ),
        (
            "information_ratio",
            benchmark.information_ratio,
        ),
        (
            "alpha",
            benchmark.alpha,
        ),
        (
            "beta",
            benchmark.beta,
        ),
    ]

    return pd.DataFrame(
        rows,
        columns=[
            "metric",
            "value",
        ],
    ).set_index("metric")