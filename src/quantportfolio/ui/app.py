from datetime import date

import pandas as pd
import streamlit as st

from quantportfolio.ui.client import (
    DEFAULT_API_URL,
    check_api_health,
    run_research,
)


st.set_page_config(
    page_title="QuantPortfolio",
    page_icon="📈",
    layout="wide",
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
            "Both series are normalized to "
            "a starting value of 1.0."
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
            "Metric": (
                "Total Return"
            ),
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
        pd.DataFrame(rows),
        use_container_width=True,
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
        use_container_width=True,
        hide_index=True,
    )

    chart = (
        frame[
            [
                "symbol",
                "percentage_risk_contribution",
            ]
        ]
        .set_index("symbol")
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
            .rename("weight")
            .reset_index()
            .rename(
                columns={
                    "index": "symbol",
                }
            )
        )

        latest["weight"] = (
            latest["weight"]
            .map(
                lambda value: (
                    f"{value:.2%}"
                )
            )
        )

        st.dataframe(
            latest,
            use_container_width=True,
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
            "No benchmark comparison was requested."
        )
        return

    row1 = st.columns(5)

    row1[0].metric(
        "Excess Return",
        _format_percent(
            benchmark[
                "excess_total_return"
            ]
        ),
    )

    row1[1].metric(
        "Tracking Error",
        _format_percent(
            benchmark[
                "tracking_error"
            ]
        ),
    )

    row1[2].metric(
        "Information Ratio",
        _format_number(
            benchmark[
                "information_ratio"
            ]
        ),
    )

    row1[3].metric(
        "Alpha",
        _format_percent(
            benchmark[
                "alpha"
            ]
        ),
    )

    row1[4].metric(
        "Beta",
        _format_number(
            benchmark[
                "beta"
            ]
        ),
    )


st.title(
    "QuantPortfolio"
)

st.caption(
    "Portfolio research, backtesting, "
    "optimization, and risk analytics."
)


with st.sidebar:
    st.header(
        "Research Configuration"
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
            "Enter one Yahoo Finance symbol per line."
        ),
    )

    start_date = st.date_input(
        "Start date",
        value=date(
            2023,
            1,
            1,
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
        "Strategy",
        options=[
            "equal_weight",
            "minimum_variance",
            "maximum_sharpe",
        ],
        format_func=lambda value: {
            "equal_weight": (
                "Equal Weight"
            ),
            "minimum_variance": (
                "Minimum Variance"
            ),
            "maximum_sharpe": (
                "Maximum Sharpe"
            ),
        }[value],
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
            "Example: ^NSEI for NIFTY 50."
        ),
    )

    if strategy in {
        "minimum_variance",
        "maximum_sharpe",
    }:
        st.subheader(
            "Strategy Constraints"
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

    else:
        min_weight = 0.0
        max_weight = 1.0

    if strategy == "maximum_sharpe":
        risk_free_rate = st.number_input(
            "Annual risk-free rate",
            value=0.0,
            step=0.005,
            format="%.4f",
        )

    else:
        risk_free_rate = 0.0

    run_button = st.button(
        "Run Research",
        type="primary",
        use_container_width=True,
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


if run_button:
    symbols = [
        symbol.strip()
        for symbol
        in symbols_text.splitlines()
        if symbol.strip()
    ]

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
        "min_weight": min_weight,
        "max_weight": max_weight,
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


result = st.session_state.get(
    "research_result"
)

metadata = st.session_state.get(
    "research_metadata"
)

if result is None:
    st.info(
        "Configure a portfolio in the sidebar "
        "and click Run Research."
    )

else:
    if metadata is not None:
        strategy_name = {
            "equal_weight": (
                "Equal Weight"
            ),
            "minimum_variance": (
                "Minimum Variance"
            ),
            "maximum_sharpe": (
                "Maximum Sharpe"
            ),
        }.get(
            metadata["strategy"],
            metadata["strategy"],
        )

        st.markdown(
            (
                f"**Strategy:** {strategy_name}  \n"
                f"**Assets:** "
                f"{len(metadata['symbols'])}  \n"
                f"**Period:** "
                f"{metadata['start_date']} → "
                f"{metadata['end_date']}"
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