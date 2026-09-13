from datetime import datetime
from io import BytesIO

import pandas as pd

from quantportfolio.api.models import (
    ResearchResponse,
    StrategyComparisonResponse,
)


def _performance_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    performance = (
        research.performance
    )

    return pd.DataFrame(
        [
            {
                "Metric": "Total Return",
                "Value": performance.total_return,
            },
            {
                "Metric": "Annualized Return",
                "Value": (
                    performance.annualized_return
                ),
            },
            {
                "Metric": (
                    "Annualized Volatility"
                ),
                "Value": (
                    performance
                    .annualized_volatility
                ),
            },
            {
                "Metric": "Sharpe Ratio",
                "Value": (
                    performance.sharpe_ratio
                ),
            },
            {
                "Metric": (
                    "Downside Deviation"
                ),
                "Value": (
                    performance
                    .downside_deviation
                ),
            },
            {
                "Metric": "Sortino Ratio",
                "Value": (
                    performance.sortino_ratio
                ),
            },
            {
                "Metric": "Calmar Ratio",
                "Value": (
                    performance.calmar_ratio
                ),
            },
            {
                "Metric": "Historical VaR",
                "Value": (
                    performance.historical_var
                ),
            },
            {
                "Metric": "Historical CVaR",
                "Value": (
                    performance.historical_cvar
                ),
            },
            {
                "Metric": (
                    "Maximum Drawdown"
                ),
                "Value": (
                    performance.maximum_drawdown
                ),
            },
            {
                "Metric": (
                    "Maximum Drawdown Duration"
                ),
                "Value": (
                    performance
                    .maximum_drawdown_duration
                ),
            },
        ]
    )


def _trading_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    trading = research.trading

    return pd.DataFrame(
        [
            {
                "Metric": "Total Turnover",
                "Value": (
                    trading.total_turnover
                ),
            },
            {
                "Metric": "Average Turnover",
                "Value": (
                    trading.average_turnover
                ),
            },
            {
                "Metric": (
                    "Total Transaction Costs"
                ),
                "Value": (
                    trading
                    .total_transaction_costs
                ),
            },
        ]
    )


def _risk_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    if not research.risk_decomposition:
        return pd.DataFrame(
            columns=[
                "Symbol",
                "Weight",
                "Marginal Risk Contribution",
                "Component Risk Contribution",
                "Percentage Risk Contribution",
            ]
        )

    return pd.DataFrame(
        [
            {
                "Symbol": item.symbol,
                "Weight": item.weight,
                "Marginal Risk Contribution": (
                    item
                    .marginal_risk_contribution
                ),
                "Component Risk Contribution": (
                    item
                    .component_risk_contribution
                ),
                "Percentage Risk Contribution": (
                    item
                    .percentage_risk_contribution
                ),
            }
            for item
            in research.risk_decomposition
        ]
    )


def _benchmark_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    benchmark = research.benchmark

    if benchmark is None:
        return pd.DataFrame(
            columns=[
                "Metric",
                "Value",
            ]
        )

    return pd.DataFrame(
        [
            {
                "Metric": (
                    "Excess Total Return"
                ),
                "Value": (
                    benchmark
                    .excess_total_return
                ),
            },
            {
                "Metric": "Tracking Error",
                "Value": (
                    benchmark.tracking_error
                ),
            },
            {
                "Metric": (
                    "Information Ratio"
                ),
                "Value": (
                    benchmark.information_ratio
                ),
            },
            {
                "Metric": "Alpha",
                "Value": benchmark.alpha,
            },
            {
                "Metric": "Beta",
                "Value": benchmark.beta,
            },
        ]
    )


def _portfolio_value_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Timestamp": point.timestamp,
                "Portfolio Value": (
                    point.value
                ),
            }
            for point
            in research.portfolio_value
        ]
    )


def _returns_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Timestamp": point.timestamp,
                "Net Return": point.value,
            }
            for point
            in research.net_portfolio_returns
        ]
    )


def _weights_frame(
    research: ResearchResponse,
) -> pd.DataFrame:
    rows: list[dict] = []

    for point in (
        research.portfolio_weights
    ):
        row = {
            "Timestamp": point.timestamp,
        }

        row.update(
            point.weights
        )

        rows.append(
            row
        )

    return pd.DataFrame(
        rows
    )


def _strategy_comparison_frame(
    comparison: StrategyComparisonResponse,
) -> pd.DataFrame:
    rows = []

    for item in comparison.results:
        performance = item.performance

        rows.append(
            {
                "Strategy": item.strategy,
                "Final Portfolio Value": (
                    item
                    .final_portfolio_value
                ),
                "Total Return": (
                    performance.total_return
                ),
                "Annualized Return": (
                    performance
                    .annualized_return
                ),
                "Annualized Volatility": (
                    performance
                    .annualized_volatility
                ),
                "Sharpe Ratio": (
                    performance.sharpe_ratio
                ),
                "Sortino Ratio": (
                    performance.sortino_ratio
                ),
                "Calmar Ratio": (
                    performance.calmar_ratio
                ),
                "Maximum Drawdown": (
                    performance
                    .maximum_drawdown
                ),
            }
        )

    return pd.DataFrame(
        rows
    )



def _make_excel_safe(
    frame: pd.DataFrame,
) -> pd.DataFrame:
    """
    Return a copy whose datetime values are safe for Excel.

    Excel does not support timezone-aware datetimes, so timezone
    information is removed while preserving the displayed local
    date/time value.
    """
    result = frame.copy()

    for column in result.columns:
        series = result[column]

        if isinstance(
            series.dtype,
            pd.DatetimeTZDtype,
        ):
            result[column] = (
                series.dt.tz_localize(None)
            )
            continue

        if series.dtype == object:
            result[column] = series.map(
                _make_excel_safe_value
            )

    if isinstance(
        result.index,
        pd.DatetimeIndex,
    ) and result.index.tz is not None:
        result.index = (
            result.index.tz_localize(None)
        )

    return result


def _make_excel_safe_value(
    value: object,
) -> object:
    """
    Convert an individual timezone-aware datetime value to
    timezone-naive form. Other values are returned unchanged.
    """
    if isinstance(
        value,
        pd.Timestamp,
    ):
        if value.tzinfo is not None:
            return value.tz_localize(None)

        return value

    if isinstance(
        value,
        datetime,
    ) and value.tzinfo is not None:
        return value.replace(
            tzinfo=None
        )

    return value


def _write_frame(
    writer: pd.ExcelWriter,
    frame: pd.DataFrame,
    *,
    sheet_name: str,
    index: bool = False,
) -> None:
    """
    Write a DataFrame after normalizing unsupported Excel values.
    """
    _make_excel_safe(
        frame
    ).to_excel(
        writer,
        sheet_name=sheet_name,
        index=index,
    )


def build_research_excel(
    research: ResearchResponse,
    comparison: (
        StrategyComparisonResponse
        | None
    ) = None,
) -> bytes:
    output = BytesIO()

    summary = pd.DataFrame(
        [
            {
                "Metric": (
                    "Final Portfolio Value"
                ),
                "Value": (
                    research
                    .final_portfolio_value
                ),
            },
            {
                "Metric": "Total Return",
                "Value": (
                    research
                    .performance
                    .total_return
                ),
            },
            {
                "Metric": (
                    "Annualized Return"
                ),
                "Value": (
                    research
                    .performance
                    .annualized_return
                ),
            },
            {
                "Metric": "Sharpe Ratio",
                "Value": (
                    research
                    .performance
                    .sharpe_ratio
                ),
            },
            {
                "Metric": (
                    "Maximum Drawdown"
                ),
                "Value": (
                    research
                    .performance
                    .maximum_drawdown
                ),
            },
        ]
    )

    with pd.ExcelWriter(
        output,
        engine="xlsxwriter",
        datetime_format=(
            "yyyy-mm-dd hh:mm:ss"
        ),
    ) as writer:
        _write_frame(
            writer,
            summary,
            sheet_name="Summary",
        )

        _write_frame(
            writer,
            _performance_frame(
                research
            ),
            sheet_name="Performance",
        )

        _write_frame(
            writer,
            _trading_frame(
                research
            ),
            sheet_name="Trading",
        )

        _write_frame(
            writer,
            _risk_frame(
                research
            ),
            sheet_name=(
                "Risk Decomposition"
            ),
        )

        _write_frame(
            writer,
            _benchmark_frame(
                research
            ),
            sheet_name="Benchmark",
        )

        _write_frame(
            writer,
            _portfolio_value_frame(
                research
            ),
            sheet_name="Portfolio Value",
        )

        _write_frame(
            writer,
            _returns_frame(
                research
            ),
            sheet_name="Net Returns",
        )

        _write_frame(
            writer,
            _weights_frame(
                research
            ),
            sheet_name="Portfolio Weights",
        )

        if comparison is not None:
            _write_frame(
                writer,
                _strategy_comparison_frame(
                    comparison
                ),
                sheet_name=(
                    "Strategy Comparison"
                ),
            )

        workbook = writer.book

        header_format = workbook.add_format(
            {
                "bold": True,
                "border": 1,
            }
        )

        percent_format = workbook.add_format(
            {
                "num_format": "0.00%",
            }
        )

        currency_format = workbook.add_format(
            {
                "num_format": "₹#,##0.00",
            }
        )

        number_format = workbook.add_format(
            {
                "num_format": "0.00",
            }
        )

        date_format = workbook.add_format(
            {
                "num_format": "yyyy-mm-dd",
            }
        )

        for worksheet in writer.sheets.values():
            worksheet.freeze_panes(
                1,
                0,
            )

            worksheet.set_row(
                0,
                None,
                header_format,
            )

            worksheet.set_column(
                0,
                0,
                28,
            )

            worksheet.set_column(
                1,
                20,
                20,
            )
        summary_sheet = writer.sheets[
            "Summary"
        ]

        summary_sheet.set_column(
            1,
            1,
            18,
        )

        performance_sheet = writer.sheets[
            "Performance"
        ]

        performance_sheet.set_column(
            1,
            1,
            18,
        )

        trading_sheet = writer.sheets[
            "Trading"
        ]

        trading_sheet.set_column(
            1,
            1,
            18,
        )

        risk_sheet = writer.sheets[
            "Risk Decomposition"
        ]

        risk_sheet.set_column(
            0,
            0,
            16,
        )

        risk_sheet.set_column(
            1,
            4,
            24,
        )

        benchmark_sheet = writer.sheets[
            "Benchmark"
        ]

        benchmark_sheet.set_column(
            1,
            1,
            18,
        )

        portfolio_value_sheet = writer.sheets[
            "Portfolio Value"
        ]

        portfolio_value_sheet.set_column(
            0,
            0,
            20,
            date_format,
        )

        portfolio_value_sheet.set_column(
            1,
            1,
            18,
            currency_format,
        )

        returns_sheet = writer.sheets[
            "Net Returns"
        ]

        returns_sheet.set_column(
            0,
            0,
            20,
            date_format,
        )

        returns_sheet.set_column(
            1,
            1,
            16,
            percent_format,
        )

        weights_sheet = writer.sheets[
            "Portfolio Weights"
        ]

        weights_sheet.set_column(
            0,
            0,
            20,
            date_format,
        )

        if len(
                _weights_frame(
                    research
                ).columns
        ) > 1:
            weights_sheet.set_column(
                1,
                len(
                    _weights_frame(
                        research
                    ).columns
                ) - 1,
                16,
                percent_format,
            )

        if comparison is not None:
            comparison_sheet = writer.sheets[
                "Strategy Comparison"
            ]

            comparison_sheet.set_column(
                0,
                0,
                22,
            )

            comparison_sheet.set_column(
                1,
                1,
                18,
                currency_format,
            )

            comparison_sheet.set_column(
                2,
                4,
                18,
                percent_format,
            )

            comparison_sheet.set_column(
                5,
                7,
                14,
                number_format,
            )

            comparison_sheet.set_column(
                8,
                8,
                18,
                percent_format,
            )

    return output.getvalue()