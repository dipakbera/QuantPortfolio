from datetime import date

import pandas as pd
import streamlit as st

import subprocess
import sys
import os
import time
from urllib.parse import urlparse

from quantportfolio.ui.client import (
    DEFAULT_API_URL,
    analyze_stock_signal,
    check_api_health,
    compare_strategies,
    run_research,
)

from quantportfolio.api.models import (
    ResearchResponse,
    StrategyComparisonResponse,
)

from quantportfolio.reporting.excel import (
    build_research_excel,
)

from quantportfolio.reporting.csv import (
    build_research_csv,
)
from quantportfolio.data.universe import (
    load_nse_equity_universe,
)
st.set_page_config(
    page_title="QuantPortfolio",
    page_icon="📈",
    layout="wide",
)

import importlib
import os
import pkgutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlparse

from fastapi import FastAPI
import quantportfolio.api as api_pkg


def _find_fastapi_target() -> str:
    module_names = [api_pkg.__name__] + [
        mod.name
        for mod in pkgutil.iter_modules(api_pkg.__path__, api_pkg.__name__ + ".")
    ]
    for mod_name in module_names:
        mod = importlib.import_module(mod_name)
        for attr_name, obj in vars(mod).items():
            if isinstance(obj, FastAPI):
                return f"{mod_name}:{attr_name}"
    raise RuntimeError("No FastAPI instance found inside quantportfolio.api")


@st.cache_resource
def _ensure_local_api_running(base_url: str):
    parsed = urlparse(base_url)
    host = parsed.hostname or "127.0.0.1"
    port = str(parsed.port or 8000)

    try:
        if check_api_health(base_url).get("status") == "ok":
            return None
    except Exception:
        pass

    asgi_target = _find_fastapi_target()
    env = os.environ.copy()
    env["PYTHONPATH"] = "/mount/src/quantportfolio/src:" + env.get("PYTHONPATH", "")

    log_file = tempfile.TemporaryFile(mode="w+", encoding="utf-8")
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            asgi_target,
            "--host",
            host,
            "--port",
            port,
        ],
        stdout=log_file,
        stderr=subprocess.STDOUT,
        env=env,
    )

    for _ in range(15):
        if proc.poll() is not None:
            break
        try:
            if check_api_health(base_url).get("status") == "ok":
                return proc
        except Exception:
            time.sleep(0.5)

    log_file.seek(0)
    startup_logs = log_file.read() or "No error output captured."
    raise RuntimeError(f"Failed to start API ({asgi_target}) at {base_url}:\n{startup_logs}")


try:
    _ensure_local_api_running(DEFAULT_API_URL)
except Exception as api_err:
    st.error(str(api_err))

# ---------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------
@st.cache_data(
    ttl=86_400,
    show_spinner=False,
)
def _load_nse_stock_options():
    securities = (
        load_nse_equity_universe()
    )

    return {
        (
            f"{security.name} "
            f"({security.yahoo_symbol})"
        ): security.yahoo_symbol
        for security in securities
    }

def _strategy_display_name(
    strategy: str,
) -> str:
    return {
        "equal_weight": "Equal Weight",
        "minimum_variance": "Minimum Variance",
        "maximum_sharpe": "Maximum Sharpe",
    }.get(
        strategy,
        strategy,
    )


def _format_percent(
    value: float,
) -> str:
    return f"{value:.2%}"


def _format_number(
    value: float,
) -> str:
    return f"{value:.2f}"


def _format_currency(
    value: float,
) -> str:
    return f"₹{value:,.2f}"


# ---------------------------------------------------------------------
# Single-research dataframe builders
# ---------------------------------------------------------------------


def _build_portfolio_value_frame(
    result: dict,
) -> pd.DataFrame:
    frame = pd.DataFrame(
        result["portfolio_value"]
    )

    frame["timestamp"] = pd.to_datetime(
        frame["timestamp"]
    )

    return frame.set_index(
        "timestamp"
    )


def _build_return_frame(
    result: dict,
) -> pd.DataFrame:
    frame = pd.DataFrame(
        result["net_portfolio_returns"]
    )

    frame["timestamp"] = pd.to_datetime(
        frame["timestamp"]
    )

    return frame.set_index(
        "timestamp"
    )


def _build_weight_frame(
    result: dict,
) -> pd.DataFrame:
    rows = []

    for point in result[
        "portfolio_weights"
    ]:
        row = {
            "timestamp": point[
                "timestamp"
            ]
        }

        row.update(
            point["weights"]
        )

        rows.append(
            row
        )

    frame = pd.DataFrame(
        rows
    )

    frame["timestamp"] = pd.to_datetime(
        frame["timestamp"]
    )

    return frame.set_index(
        "timestamp"
    )


def _build_benchmark_return_frame(
    result: dict,
) -> pd.DataFrame | None:
    benchmark_returns = result.get(
        "benchmark_returns"
    )

    if not benchmark_returns:
        return None

    frame = pd.DataFrame(
        benchmark_returns
    )

    frame["timestamp"] = pd.to_datetime(
        frame["timestamp"]
    )

    return frame.set_index(
        "timestamp"
    )


def _build_growth_comparison_frame(
    result: dict,
) -> pd.DataFrame | None:
    portfolio_value = (
        _build_portfolio_value_frame(
            result
        )
    )

    benchmark_returns = (
        _build_benchmark_return_frame(
            result
        )
    )

    if (
        portfolio_value.empty
        or benchmark_returns is None
        or benchmark_returns.empty
    ):
        return None

    portfolio_growth = (
        portfolio_value["value"]
        / portfolio_value["value"].iloc[0]
    )

    benchmark_growth = (
        1.0
        + benchmark_returns["value"]
    ).cumprod()

    frame = pd.concat(
        [
            portfolio_growth.rename(
                "Portfolio"
            ),
            benchmark_growth.rename(
                "Benchmark"
            ),
        ],
        axis=1,
        join="inner",
    )

    return frame.dropna()


def _build_drawdown_frame(
    result: dict,
) -> pd.DataFrame:
    portfolio_value = (
        _build_portfolio_value_frame(
            result
        )
    )

    running_peak = (
        portfolio_value["value"]
        .cummax()
    )

    drawdown = (
        portfolio_value["value"]
        / running_peak
        - 1.0
    )

    return drawdown.to_frame(
        name="Drawdown"
    )


# ---------------------------------------------------------------------
# Strategy-comparison dataframe builders
# ---------------------------------------------------------------------


def _build_strategy_comparison_table(
    comparison: dict,
) -> pd.DataFrame:
    rows = []

    for item in comparison["results"]:
        performance = item[
            "performance"
        ]

        rows.append(
            {
                "Strategy": (
                    _strategy_display_name(
                        item["strategy"]
                    )
                ),
                "Final Value": (
                    item[
                        "final_portfolio_value"
                    ]
                ),
                "Total Return": (
                    performance[
                        "total_return"
                    ]
                ),
                "Annualized Return": (
                    performance[
                        "annualized_return"
                    ]
                ),
                "Volatility": (
                    performance[
                        "annualized_volatility"
                    ]
                ),
                "Sharpe": (
                    performance[
                        "sharpe_ratio"
                    ]
                ),
                "Sortino": (
                    performance[
                        "sortino_ratio"
                    ]
                ),
                "Calmar": (
                    performance[
                        "calmar_ratio"
                    ]
                ),
                "Max Drawdown": (
                    performance[
                        "maximum_drawdown"
                    ]
                ),
            }
        )

    return pd.DataFrame(
        rows
    )


def _build_strategy_growth_frame(
    comparison: dict,
) -> pd.DataFrame:
    series = []

    for item in comparison[
        "results"
    ]:
        frame = pd.DataFrame(
            item[
                "portfolio_value"
            ]
        )

        if frame.empty:
            continue

        frame[
            "timestamp"
        ] = pd.to_datetime(
            frame[
                "timestamp"
            ]
        )

        frame = frame.set_index(
            "timestamp"
        )

        growth = (
            frame["value"]
            / frame["value"].iloc[0]
        )

        growth.name = (
            _strategy_display_name(
                item["strategy"]
            )
        )

        series.append(
            growth
        )

    if not series:
        return pd.DataFrame()

    return pd.concat(
        series,
        axis=1,
        join="inner",
    )


def _build_strategy_drawdown_frame(
    comparison: dict,
) -> pd.DataFrame:
    series = []

    for item in comparison[
        "results"
    ]:
        frame = pd.DataFrame(
            item[
                "portfolio_value"
            ]
        )

        if frame.empty:
            continue

        frame[
            "timestamp"
        ] = pd.to_datetime(
            frame[
                "timestamp"
            ]
        )

        frame = frame.set_index(
            "timestamp"
        )

        values = frame["value"]

        running_peak = (
            values.cummax()
        )

        drawdown = (
            values
            / running_peak
            - 1.0
        )

        drawdown.name = (
            _strategy_display_name(
                item["strategy"]
            )
        )

        series.append(
            drawdown
        )

    if not series:
        return pd.DataFrame()

    return pd.concat(
        series,
        axis=1,
        join="inner",
    )


# ---------------------------------------------------------------------
# Single-research renderers
# ---------------------------------------------------------------------


def _render_overview(
    result: dict,
) -> None:
    performance = result[
        "performance"
    ]

    st.subheader(
        "Key Metrics"
    )

    row1 = st.columns(4)

    row1[0].metric(
        "Final Value",
        _format_currency(
            result[
                "final_portfolio_value"
            ]
        ),
    )

    row1[1].metric(
        "Total Return",
        _format_percent(
            performance[
                "total_return"
            ]
        ),
    )

    row1[2].metric(
        "Annualized Return",
        _format_percent(
            performance[
                "annualized_return"
            ]
        ),
    )

    row1[3].metric(
        "Sharpe Ratio",
        _format_number(
            performance[
                "sharpe_ratio"
            ]
        ),
    )

    row2 = st.columns(4)

    row2[0].metric(
        "Volatility",
        _format_percent(
            performance[
                "annualized_volatility"
            ]
        ),
    )

    row2[1].metric(
        "Max Drawdown",
        _format_percent(
            performance[
                "maximum_drawdown"
            ]
        ),
    )

    row2[2].metric(
        "Sortino Ratio",
        _format_number(
            performance[
                "sortino_ratio"
            ]
        ),
    )

    row2[3].metric(
        "Calmar Ratio",
        _format_number(
            performance[
                "calmar_ratio"
            ]
        ),
    )

    st.subheader(
        "Portfolio Value"
    )

    portfolio_value = (
        _build_portfolio_value_frame(
            result
        )
    )

    st.line_chart(
        portfolio_value["value"]
    )

    comparison = (
        _build_growth_comparison_frame(
            result
        )
    )

    if (
        comparison is not None
        and not comparison.empty
    ):
        st.subheader(
            "Portfolio vs Benchmark Growth"
        )

        st.caption(
            "Both series are normalized "
            "to a starting value of 1.0."
        )

        st.line_chart(
            comparison
        )

    st.subheader(
        "Drawdown"
    )

    drawdown = (
        _build_drawdown_frame(
            result
        )
    )

    st.line_chart(
        drawdown
    )


def _render_performance(
    result: dict,
) -> None:
    performance = result[
        "performance"
    ]

    rows = [
        {
            "Metric": "Total Return",
            "Value": _format_percent(
                performance[
                    "total_return"
                ]
            ),
        },
        {
            "Metric": (
                "Annualized Return"
            ),
            "Value": _format_percent(
                performance[
                    "annualized_return"
                ]
            ),
        },
        {
            "Metric": (
                "Annualized Volatility"
            ),
            "Value": _format_percent(
                performance[
                    "annualized_volatility"
                ]
            ),
        },
        {
            "Metric": (
                "Sharpe Ratio"
            ),
            "Value": _format_number(
                performance[
                    "sharpe_ratio"
                ]
            ),
        },
        {
            "Metric": (
                "Downside Deviation"
            ),
            "Value": _format_percent(
                performance[
                    "downside_deviation"
                ]
            ),
        },
        {
            "Metric": (
                "Sortino Ratio"
            ),
            "Value": _format_number(
                performance[
                    "sortino_ratio"
                ]
            ),
        },
        {
            "Metric": (
                "Calmar Ratio"
            ),
            "Value": _format_number(
                performance[
                    "calmar_ratio"
                ]
            ),
        },
        {
            "Metric": (
                "Historical VaR"
            ),
            "Value": _format_percent(
                performance[
                    "historical_var"
                ]
            ),
        },
        {
            "Metric": (
                "Historical CVaR"
            ),
            "Value": _format_percent(
                performance[
                    "historical_cvar"
                ]
            ),
        },
        {
            "Metric": (
                "Maximum Drawdown"
            ),
            "Value": _format_percent(
                performance[
                    "maximum_drawdown"
                ]
            ),
        },
        {
            "Metric": (
                "Maximum Drawdown Duration"
            ),
            "Value": str(
                performance[
                    "maximum_drawdown_duration"
                ]
            ),
        },
    ]

    st.dataframe(
        pd.DataFrame(
            rows
        ),
        width="stretch",
        hide_index=True,
    )

    st.subheader(
        "Net Portfolio Returns"
    )

    returns = (
        _build_return_frame(
            result
        )
    )

    st.line_chart(
        returns["value"]
    )


def _render_risk(
    result: dict,
) -> None:
    risk = result.get(
        "risk_decomposition"
    )

    if not risk:
        st.info(
            "Risk decomposition unavailable."
        )
        return

    frame = pd.DataFrame(
        risk
    )

    st.subheader(
        "Risk Contribution"
    )

    st.dataframe(
        frame,
        width="stretch",
        hide_index=True,
    )

    chart = (
        frame[
            [
                "symbol",
                "percentage_risk_contribution",
            ]
        ]
        .set_index(
            "symbol"
        )
    )

    st.bar_chart(
        chart
    )


def _render_allocation(
    result: dict,
) -> None:
    weights = (
        _build_weight_frame(
            result
        )
    )

    st.subheader(
        "Portfolio Weights Through Time"
    )

    st.line_chart(
        weights
    )

    if not weights.empty:
        st.subheader(
            "Latest Portfolio Weights"
        )

        latest = (
            weights
            .iloc[-1]
            .rename(
                "weight"
            )
            .reset_index()
            .rename(
                columns={
                    "index": "symbol",
                }
            )
        )

        latest[
            "weight"
        ] = latest[
            "weight"
        ].map(
            lambda value: (
                f"{value:.2%}"
            )
        )

        st.dataframe(
            latest,
            width="stretch",
            hide_index=True,
        )


def _render_trading(
    result: dict,
) -> None:
    trading = result[
        "trading"
    ]

    col1, col2, col3 = (
        st.columns(3)
    )

    col1.metric(
        "Total Turnover",
        _format_number(
            trading[
                "total_turnover"
            ]
        ),
    )

    col2.metric(
        "Average Turnover",
        _format_number(
            trading[
                "average_turnover"
            ]
        ),
    )

    col3.metric(
        "Transaction Costs",
        _format_percent(
            trading[
                "total_transaction_costs"
            ]
        ),
    )


def _render_benchmark(
    result: dict,
) -> None:
    benchmark = result.get(
        "benchmark"
    )

    if benchmark is None:
        st.info(
            "No benchmark comparison "
            "was requested."
        )
        return

    columns = st.columns(5)

    columns[0].metric(
        "Excess Return",
        _format_percent(
            benchmark[
                "excess_total_return"
            ]
        ),
    )

    columns[1].metric(
        "Tracking Error",
        _format_percent(
            benchmark[
                "tracking_error"
            ]
        ),
    )

    columns[2].metric(
        "Information Ratio",
        _format_number(
            benchmark[
                "information_ratio"
            ]
        ),
    )

    columns[3].metric(
        "Alpha",
        _format_percent(
            benchmark[
                "alpha"
            ]
        ),
    )

    columns[4].metric(
        "Beta",
        _format_number(
            benchmark[
                "beta"
            ]
        ),
    )


# ---------------------------------------------------------------------
# Strategy-comparison renderer
# ---------------------------------------------------------------------


def _render_strategy_comparison(
    comparison: dict,
) -> None:
    st.header(
        "Strategy Comparison"
    )

    st.caption(
        "Compare portfolio construction "
        "methods using the same assets, "
        "period, costs, and constraints."
    )

    table = (
        _build_strategy_comparison_table(
            comparison
        )
    )

    if table.empty:
        st.info(
            "No comparison results available."
        )
        return

    display_table = (
        table.copy()
    )

    display_table[
        "Final Value"
    ] = display_table[
        "Final Value"
    ].map(
        lambda value: (
            f"₹{value:,.2f}"
        )
    )

    for column in [
        "Total Return",
        "Annualized Return",
        "Volatility",
        "Max Drawdown",
    ]:
        display_table[
            column
        ] = display_table[
            column
        ].map(
            lambda value: (
                f"{value:.2%}"
            )
        )

    for column in [
        "Sharpe",
        "Sortino",
        "Calmar",
    ]:
        display_table[
            column
        ] = display_table[
            column
        ].map(
            lambda value: (
                f"{value:.2f}"
            )
        )

    st.dataframe(
        display_table,
        width="stretch",
        hide_index=True,
    )

    st.subheader(
        "Strategy Highlights"
    )

    best_return = table.loc[
        table[
            "Annualized Return"
        ].idxmax()
    ]

    lowest_volatility = table.loc[
        table[
            "Volatility"
        ].idxmin()
    ]

    best_sharpe = table.loc[
        table[
            "Sharpe"
        ].idxmax()
    ]

    lowest_drawdown = table.loc[
        table[
            "Max Drawdown"
        ].idxmax()
    ]

    columns = st.columns(4)

    columns[0].metric(
        "Highest Return",
        best_return[
            "Strategy"
        ],
        _format_percent(
            best_return[
                "Annualized Return"
            ]
        ),
    )

    columns[1].metric(
        "Lowest Volatility",
        lowest_volatility[
            "Strategy"
        ],
        _format_percent(
            lowest_volatility[
                "Volatility"
            ]
        ),
    )

    columns[2].metric(
        "Best Sharpe",
        best_sharpe[
            "Strategy"
        ],
        _format_number(
            best_sharpe[
                "Sharpe"
            ]
        ),
    )

    columns[3].metric(
        "Smallest Drawdown",
        lowest_drawdown[
            "Strategy"
        ],
        _format_percent(
            lowest_drawdown[
                "Max Drawdown"
            ]
        ),
    )

    st.subheader(
        "Strategy Growth Comparison"
    )

    growth = (
        _build_strategy_growth_frame(
            comparison
        )
    )

    if growth.empty:
        st.info(
            "No strategy growth "
            "data available."
        )

    else:
        st.caption(
            "Each strategy is normalized "
            "to a starting value of 1.0."
        )

        st.line_chart(
            growth
        )

    st.subheader(
        "Strategy Drawdown Comparison"
    )

    drawdown = (
        _build_strategy_drawdown_frame(
            comparison
        )
    )

    if drawdown.empty:
        st.info(
            "No drawdown data available."
        )

    else:
        st.line_chart(
            drawdown
        )

def _render_stock_signal_analysis(
    result: dict,
) -> None:
    st.header(
        "Stock Signal Analysis"
    )

    st.caption(
        "Quantitative decision-support indication "
        "based on trend, momentum, volatility, "
        "and benchmark-relative strength."
    )

    indication = result[
        "indication"
    ].replace(
        "_",
        " ",
    ).upper()

    top_columns = st.columns(3)

    top_columns[0].metric(
        "Current Indication",
        indication,
    )

    top_columns[1].metric(
        "Composite Score",
        str(
            result["score"]
        ),
    )

    top_columns[2].metric(
        "Signals Available",
        (
            f"{result['available_signals']}"
            " / 4"
        ),
    )

    st.caption(
        result["reason"]
    )

    st.caption(
        "This is a quantitative model indication, "
        "not a guarantee of future performance "
        "or personalized investment advice."
    )

    st.subheader(
        "Signal Evidence"
    )

    evidence_rows = []

    signal_definitions = [
        (
            "Trend",
            "trend",
        ),
        (
            "Momentum",
            "momentum",
        ),
        (
            "Volatility",
            "volatility",
        ),
        (
            "Relative Strength",
            "relative_strength",
        ),
    ]

    for label, key in signal_definitions:
        signal = result[key]

        value = signal.get(
            "value"
        )

        if value is None:
            display_value = "N/A"

        elif key == "trend":
            display_value = (
                f"{value:,.2f}"
            )

        elif key == "volatility":
            display_value = (
                f"{value:.2f}x"
            )

        else:
            display_value = (
                f"{value:.2%}"
            )

        evidence_rows.append(
            {
                "Signal": label,
                "Direction": (
                    signal[
                        "direction"
                    ]
                    .replace(
                        "_",
                        " ",
                    )
                    .title()
                ),
                "Value": (
                    display_value
                ),
                "Reason": (
                    signal["reason"]
                ),
            }
        )

    st.dataframe(
        pd.DataFrame(
            evidence_rows
        ),
        width="stretch",
        hide_index=True,
    )

    st.subheader(
        "Historical Validation"
    )

    strategy = result[
        "strategy_performance"
    ]

    buy_hold = result[
        "buy_and_hold_performance"
    ]

    performance_rows = [
        {
            "Metric": "Total Return",
            "Signal Strategy": (
                _format_percent(
                    strategy[
                        "total_return"
                    ]
                )
            ),
            "Buy & Hold": (
                _format_percent(
                    buy_hold[
                        "total_return"
                    ]
                )
            ),
        },
        {
            "Metric": (
                "Annualized Return"
            ),
            "Signal Strategy": (
                _format_percent(
                    strategy[
                        "annualized_return"
                    ]
                )
            ),
            "Buy & Hold": (
                _format_percent(
                    buy_hold[
                        "annualized_return"
                    ]
                )
            ),
        },
        {
            "Metric": (
                "Annualized Volatility"
            ),
            "Signal Strategy": (
                _format_percent(
                    strategy[
                        "annualized_volatility"
                    ]
                )
            ),
            "Buy & Hold": (
                _format_percent(
                    buy_hold[
                        "annualized_volatility"
                    ]
                )
            ),
        },
        {
            "Metric": "Sharpe Ratio",
            "Signal Strategy": (
                _format_number(
                    strategy[
                        "sharpe_ratio"
                    ]
                )
            ),
            "Buy & Hold": (
                _format_number(
                    buy_hold[
                        "sharpe_ratio"
                    ]
                )
            ),
        },
        {
            "Metric": (
                "Maximum Drawdown"
            ),
            "Signal Strategy": (
                _format_percent(
                    strategy[
                        "maximum_drawdown"
                    ]
                )
            ),
            "Buy & Hold": (
                _format_percent(
                    buy_hold[
                        "maximum_drawdown"
                    ]
                )
            ),
        },
    ]

    st.dataframe(
        pd.DataFrame(
            performance_rows
        ),
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Historical validation compares the "
        "signal strategy with continuous "
        "buy-and-hold over the selected period."
    )


# ---------------------------------------------------------------------
# Main page
# ---------------------------------------------------------------------


st.title(
    "QuantPortfolio"
)

st.caption(
    "Portfolio research, backtesting, "
    "optimization, and risk analytics."
)


# ---------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------


with st.sidebar:
    st.header(
        "Research Configuration"
    )

    start_date = st.date_input(
        "Start date",
        value=date(
            2023,
            1,
            1,
        ),
    )
    api_url = st.text_input(
        "API URL",
        value=DEFAULT_API_URL,
    )

    symbols_text = st.text_area(
        "Symbols",
        value=(
            "RELIANCE.NS\n"
            "TCS.NS\n"
            "INFY.NS\n"
            "HDFCBANK.NS"
        ),
        help=(
            "Enter one Yahoo Finance "
            "symbol per line."
        ),
    )


    end_date = st.date_input(
        "End date",
        value=date(
            2026,
            1,
            1,
        ),
    )

    strategy = st.selectbox(
        "Single Research Strategy",
        options=[
            "equal_weight",
            "minimum_variance",
            "maximum_sharpe",
        ],
        format_func=(
            _strategy_display_name
        ),
    )

    initial_capital = st.number_input(
        "Initial capital",
        min_value=1.0,
        value=100_000.0,
        step=10_000.0,
    )

    lookback_observations = (
        st.number_input(
            "Lookback observations",
            min_value=1,
            value=60,
            step=1,
        )
    )

    rebalance_interval = (
        st.number_input(
            "Rebalance interval",
            min_value=1,
            value=21,
            step=1,
        )
    )

    transaction_cost_rate = (
        st.number_input(
            "Transaction cost rate",
            min_value=0.0,
            value=0.001,
            step=0.0001,
            format="%.4f",
        )
    )

    benchmark_symbol = st.text_input(
        "Benchmark",
        value="^NSEI",
        help=(
            "^NSEI represents the "
            "NIFTY 50 index on Yahoo Finance."
        ),
    )

    with st.expander(
        "Optimization Settings",
        expanded=False,
    ):
        st.caption(
            "Used by optimization strategies. "
            "Equal Weight ignores these "
            "allocation constraints."
        )

        min_weight = st.number_input(
            "Minimum weight",
            min_value=0.0,
            max_value=1.0,
            value=0.0,
            step=0.05,
        )

        max_weight = st.number_input(
            "Maximum weight",
            min_value=0.0,
            max_value=1.0,
            value=1.0,
            step=0.05,
        )

        risk_free_rate = (
            st.number_input(
                "Annual risk-free rate",
                value=0.0,
                step=0.005,
                format="%.4f",
                help=(
                    "Used by Maximum "
                    "Sharpe optimization."
                ),
            )
        )

    run_button = st.button(
        "Run Research",
        type="primary",
        width="stretch",
    )

    compare_button = st.button(
        "Compare Strategies",
        width="stretch",
    )
    st.divider()

    st.header(
        "Stock Signal Analysis"
    )

    try:
        nse_options = (
            _load_nse_stock_options()
        )

        option_labels = list(
            nse_options.keys()
        )

        default_index = 0

        for index, label in enumerate(
                option_labels
        ):
            if nse_options[label] == "INFY.NS":
                default_index = index
                break

        selected_stock = st.selectbox(
            "Stock",
            options=option_labels,
            index=default_index,
            help=(
                "Search by NSE company name "
                "or Yahoo Finance symbol."
            ),
        )

        signal_symbol = (
            nse_options[selected_stock]
        )

    except Exception as exc:
        st.warning(
            "Could not load the NSE stock list. "
            "Enter the Yahoo Finance symbol manually."
        )

        signal_symbol = st.text_input(
            "Stock symbol",
            value="INFY.NS",
        )

    with st.expander(
        "Signal Settings",
        expanded=False,
    ):
        signal_trend_window = st.number_input(
            "Trend window",
            min_value=2,
            value=50,
            step=1,
        )

        signal_momentum_periods = st.number_input(
            "Momentum periods",
            min_value=1,
            value=20,
            step=1,
        )

        signal_volatility_recent = st.number_input(
            "Recent volatility window",
            min_value=2,
            value=20,
            step=1,
        )

        signal_volatility_reference = st.number_input(
            "Reference volatility window",
            min_value=2,
            value=20,
            step=1,
        )

        signal_relative_strength = st.number_input(
            "Relative strength periods",
            min_value=1,
            value=20,
            step=1,
        )

    analyze_signal_button = st.button(
        "Analyze Stock",
        width="stretch",
    )

    try:
        health = check_api_health(
            api_url
        )

        if health.get(
            "status"
        ) == "ok":
            st.success(
                "API connected"
            )

    except Exception:
        st.warning(
            "API is not currently reachable."
        )


# ---------------------------------------------------------------------
# Input normalization
# ---------------------------------------------------------------------


symbols = [
    symbol.strip()
    for symbol in symbols_text.splitlines()
    if symbol.strip()
]


# ---------------------------------------------------------------------
# Single research request
# ---------------------------------------------------------------------


if run_button:
    payload = {
        "symbols": symbols,
        "start_date": (
            start_date.isoformat()
        ),
        "end_date": (
            end_date.isoformat()
        ),
        "strategy": strategy,
        "initial_capital": (
            initial_capital
        ),
        "lookback_observations": int(
            lookback_observations
        ),
        "rebalance_interval": int(
            rebalance_interval
        ),
        "transaction_cost_rate": (
            transaction_cost_rate
        ),
        "benchmark_symbol": (
            benchmark_symbol.strip()
            or None
        ),
        "min_weight": (
            min_weight
        ),
        "max_weight": (
            max_weight
        ),
        "risk_free_rate": (
            risk_free_rate
        ),
        "observations_per_year": 252,
        "confidence_level": 0.95,
    }

    try:
        with st.spinner(
            "Running portfolio research..."
        ):
            result = run_research(
                payload=payload,
                api_url=api_url,
            )

        st.session_state[
            "research_result"
        ] = result

        st.session_state[
            "research_metadata"
        ] = {
            "symbols": symbols,
            "strategy": strategy,
            "start_date": (
                start_date.isoformat()
            ),
            "end_date": (
                end_date.isoformat()
            ),
            "benchmark_symbol": (
                benchmark_symbol.strip()
                or None
            ),
        }

    except Exception as exc:
        st.error(
            str(exc)
        )


# ---------------------------------------------------------------------
# Strategy comparison request
# ---------------------------------------------------------------------


if compare_button:
    comparison_payload = {
        "symbols": symbols,
        "start_date": (
            start_date.isoformat()
        ),
        "end_date": (
            end_date.isoformat()
        ),
        "strategies": [
            "equal_weight",
            "minimum_variance",
            "maximum_sharpe",
        ],
        "initial_capital": (
            initial_capital
        ),
        "lookback_observations": int(
            lookback_observations
        ),
        "rebalance_interval": int(
            rebalance_interval
        ),
        "transaction_cost_rate": (
            transaction_cost_rate
        ),
        "benchmark_symbol": (
            benchmark_symbol.strip()
            or None
        ),
        "min_weight": (
            min_weight
        ),
        "max_weight": (
            max_weight
        ),
        "risk_free_rate": (
            risk_free_rate
        ),
        "observations_per_year": 252,
        "confidence_level": 0.95,
    }

    try:
        with st.spinner(
            "Comparing strategies..."
        ):
            comparison = (
                compare_strategies(
                    payload=(
                        comparison_payload
                    ),
                    api_url=api_url,
                )
            )

        st.session_state[
            "strategy_comparison"
        ] = comparison

        st.session_state[
            "comparison_metadata"
        ] = {
            "symbols": symbols,
            "start_date": (
                start_date.isoformat()
            ),
            "end_date": (
                end_date.isoformat()
            ),
        }

    except Exception as exc:
        st.error(
            str(exc)
        )

# ---------------------------------------------------------------------
# Stock signal analysis request
# ---------------------------------------------------------------------


if analyze_signal_button:
    signal_payload = {
        "symbol": (
            signal_symbol.strip()
        ),
        "benchmark_symbol": (
            benchmark_symbol.strip()
        ),
        "start_date": (
            start_date.isoformat()
        ),
        "end_date": (
            end_date.isoformat()
        ),
        "trend_window": int(
            signal_trend_window
        ),
        "momentum_periods": int(
            signal_momentum_periods
        ),
        "volatility_recent_window": int(
            signal_volatility_recent
        ),
        "volatility_reference_window": int(
            signal_volatility_reference
        ),
        "relative_strength_periods": int(
            signal_relative_strength
        ),
        "initial_capital": (
            initial_capital
        ),
        "transaction_cost_rate": (
            transaction_cost_rate
        ),
        "risk_free_rate": (
            risk_free_rate
        ),
        "observations_per_year": 252,
    }

    try:
        with st.spinner(
            "Analyzing stock signals..."
        ):
            signal_result = (
                analyze_stock_signal(
                    payload=signal_payload,
                    api_url=api_url,
                )
            )

        st.session_state[
            "stock_signal_result"
        ] = signal_result

        st.session_state[
            "stock_signal_metadata"
        ] = {
            "symbol": (
                signal_symbol.strip()
            ),
            "benchmark_symbol": (
                benchmark_symbol.strip()
            ),
            "start_date": (
                start_date.isoformat()
            ),
            "end_date": (
                end_date.isoformat()
            ),
        }

    except Exception as exc:
        st.error(
            str(exc)
        )


# ---------------------------------------------------------------------
# Retrieve session results
# ---------------------------------------------------------------------


result = st.session_state.get(
    "research_result"
)

metadata = st.session_state.get(
    "research_metadata"
)

comparison = (
    st.session_state.get(
        "strategy_comparison"
    )
)
signal_result = (
    st.session_state.get(
        "stock_signal_result"
    )
)

signal_metadata = (
    st.session_state.get(
        "stock_signal_metadata"
    )
)


# ---------------------------------------------------------------------
# Single research display
# ---------------------------------------------------------------------


if result is None:
    st.info(
        "Configure a portfolio in the sidebar "
        "and choose Run Research or "
        "Compare Strategies."
    )

else:
    if metadata is not None:
        st.markdown(
            (
                f"**Strategy:** "
                f"{_strategy_display_name(metadata['strategy'])}"
                f"  \n"
                f"**Assets:** "
                f"{len(metadata['symbols'])}"
                f"  \n"
                f"**Period:** "
                f"{metadata['start_date']} "
                f"→ {metadata['end_date']}"
            )
        )

    (
        overview_tab,
        performance_tab,
        risk_tab,
        allocation_tab,
        trading_tab,
        benchmark_tab,
    ) = st.tabs(
        [
            "Overview",
            "Performance",
            "Risk",
            "Allocation",
            "Trading",
            "Benchmark",
        ]
    )

    with overview_tab:
        _render_overview(
            result
        )

    with performance_tab:
        _render_performance(
            result
        )

    with risk_tab:
        _render_risk(
            result
        )

    with allocation_tab:
        _render_allocation(
            result
        )

    with trading_tab:
        _render_trading(
            result
        )

    with benchmark_tab:
        _render_benchmark(
            result
        )


# ---------------------------------------------------------------------
# Strategy comparison display
# ---------------------------------------------------------------------


if comparison is not None:
    st.divider()

    _render_strategy_comparison(
        comparison
    )

if signal_result is not None:
    st.divider()

    if signal_metadata is not None:
        st.markdown(
            (
                f"**Stock:** "
                f"{signal_metadata['symbol']}"
                f"  \n"
                f"**Benchmark:** "
                f"{signal_metadata['benchmark_symbol']}"
                f"  \n"
                f"**Period:** "
                f"{signal_metadata['start_date']} "
                f"→ "
                f"{signal_metadata['end_date']}"
            )
        )

    _render_stock_signal_analysis(
        signal_result
    )

if result is not None:
    st.divider()

    st.header(
        "Export"
    )

    research_model = (
        ResearchResponse.model_validate(
            result
        )
    )

    comparison_model = None

    if comparison is not None:
        comparison_model = (
            StrategyComparisonResponse
            .model_validate(
                comparison
            )
        )

    workbook_bytes = (
        build_research_excel(
            research=research_model,
            comparison=comparison_model,
        )
    )

    st.download_button(
        label=(
            "Download Excel Report"
        ),
        data=workbook_bytes,
        file_name=(
            "quantportfolio_report.xlsx"
        ),
        mime=(
            "application/"
            "vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        width="stretch",
    )

    st.subheader(
        "CSV Exports"
    )

    csv_col1, csv_col2 = (
        st.columns(2)
    )

    portfolio_value_csv = (
        build_research_csv(
            research=research_model,
            kind="portfolio_value",
        )
    )

    csv_col1.download_button(
        label=(
            "Download Portfolio Value CSV"
        ),
        data=portfolio_value_csv,
        file_name=(
            "portfolio_value.csv"
        ),
        mime="text/csv",
        width="stretch",
    )

    net_returns_csv = (
        build_research_csv(
            research=research_model,
            kind="net_returns",
        )
    )

    csv_col2.download_button(
        label=(
            "Download Net Returns CSV"
        ),
        data=net_returns_csv,
        file_name=(
            "net_returns.csv"
        ),
        mime="text/csv",
        width="stretch",
    )

    csv_col3, csv_col4 = (
        st.columns(2)
    )

    portfolio_weights_csv = (
        build_research_csv(
            research=research_model,
            kind="portfolio_weights",
        )
    )

    csv_col3.download_button(
        label=(
            "Download Portfolio Weights CSV"
        ),
        data=portfolio_weights_csv,
        file_name=(
            "portfolio_weights.csv"
        ),
        mime="text/csv",
        width="stretch",
    )

    if comparison_model is not None:
        strategy_comparison_csv = (
            build_research_csv(
                research=research_model,
                comparison=comparison_model,
                kind="strategy_comparison",
            )
        )

        csv_col4.download_button(
            label=(
                "Download Strategy Comparison CSV"
            ),
            data=strategy_comparison_csv,
            file_name=(
                "strategy_comparison.csv"
            ),
            mime="text/csv",
            width="stretch",
        )

