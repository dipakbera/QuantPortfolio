from datetime import datetime, time

import pandas as pd

from quantportfolio.api.models import (
    SignalAnalysisRequest,
    SignalAnalysisResponse,
    SignalEvidenceResponse,
    SignalPerformanceResponse,
)
from quantportfolio.data.models import (
    MarketData,
)
from quantportfolio.data.sources.base import (
    DataSource,
)
from quantportfolio.signals import (
    SignalPerformanceSummary,
    SignalResult,
    analyze_stock_signal,
)


def execute_signal_analysis_request(
    request: SignalAnalysisRequest,
    data_source: DataSource,
) -> SignalAnalysisResponse:
    symbol = request.symbol.strip()
    benchmark_symbol = request.benchmark_symbol.strip()

    if not symbol:
        raise ValueError(
            "symbol cannot be empty."
        )

    if not benchmark_symbol:
        raise ValueError(
            "benchmark_symbol cannot be empty."
        )

    if symbol == benchmark_symbol:
        raise ValueError(
            "symbol and benchmark_symbol must be different."
        )

    if request.start_date >= request.end_date:
        raise ValueError(
            "start_date must be earlier than end_date."
        )

    start = datetime.combine(
        request.start_date,
        time.min,
    )

    end = datetime.combine(
        request.end_date,
        time.min,
    )

    asset_market_data = data_source.get_daily_data(
        symbols=[symbol],
        start=start,
        end=end,
    )

    benchmark_market_data = data_source.get_daily_data(
        symbols=[benchmark_symbol],
        start=start,
        end=end,
    )

    asset_prices = _extract_close_prices(
        asset_market_data,
        symbol=symbol,
    )

    benchmark_prices = _extract_close_prices(
        benchmark_market_data,
        symbol=benchmark_symbol,
    )

    analysis = analyze_stock_signal(
        asset_prices,
        benchmark_prices,
        trend_window=request.trend_window,
        momentum_periods=request.momentum_periods,
        volatility_recent_window=(
            request.volatility_recent_window
        ),
        volatility_reference_window=(
            request.volatility_reference_window
        ),
        relative_strength_periods=(
            request.relative_strength_periods
        ),
        initial_capital=request.initial_capital,
        transaction_cost_rate=(
            request.transaction_cost_rate
        ),
        risk_free_rate=request.risk_free_rate,
        observations_per_year=(
            request.observations_per_year
        ),
    )

    return SignalAnalysisResponse(
        symbol=symbol,
        benchmark_symbol=benchmark_symbol,
        indication=(
            analysis.composite.indication.value
        ),
        score=analysis.composite.score,
        available_signals=(
            analysis.composite.available_signals
        ),
        reason=analysis.composite.reason,
        trend=_build_evidence_response(
            analysis.trend
        ),
        momentum=_build_evidence_response(
            analysis.momentum
        ),
        volatility=_build_evidence_response(
            analysis.volatility
        ),
        relative_strength=_build_evidence_response(
            analysis.relative_strength
        ),
        strategy_performance=(
            _build_performance_response(
                analysis.evaluation.strategy
            )
        ),
        buy_and_hold_performance=(
            _build_performance_response(
                analysis.evaluation.buy_and_hold
            )
        ),
    )


def _extract_close_prices(
    market_data: MarketData,
    *,
    symbol: str,
) -> pd.Series:
    frame = market_data.frame

    required_columns = {
        "timestamp",
        "symbol",
        "close",
    }

    missing_columns = (
        required_columns
        - set(frame.columns)
    )

    if missing_columns:
        raise ValueError(
            "Market data is missing required columns: "
            + ", ".join(
                sorted(missing_columns)
            )
            + "."
        )

    symbol_frame = frame.loc[
        frame["symbol"] == symbol,
        [
            "timestamp",
            "close",
        ],
    ].copy()

    if symbol_frame.empty:
        raise ValueError(
            f"No market data is available for {symbol}."
        )

    symbol_frame["timestamp"] = pd.to_datetime(
        symbol_frame["timestamp"]
    )

    symbol_frame["close"] = pd.to_numeric(
        symbol_frame["close"],
        errors="coerce",
    )

    symbol_frame = (
        symbol_frame
        .dropna(
            subset=[
                "timestamp",
                "close",
            ]
        )
        .sort_values("timestamp")
    )

    if symbol_frame.empty:
        raise ValueError(
            f"No usable closing prices are available "
            f"for {symbol}."
        )

    if symbol_frame["timestamp"].duplicated().any():
        raise ValueError(
            f"Duplicate timestamps found for {symbol}."
        )

    return pd.Series(
        data=symbol_frame["close"].to_numpy(
            dtype=float
        ),
        index=pd.DatetimeIndex(
            symbol_frame["timestamp"]
        ),
        name=symbol,
        dtype=float,
    )


def _build_evidence_response(
    signal: SignalResult,
) -> SignalEvidenceResponse:
    return SignalEvidenceResponse(
        direction=signal.direction.value,
        value=(
            float(signal.value)
            if signal.value is not None
            else None
        ),
        reason=signal.reason,
    )


def _build_performance_response(
    summary: SignalPerformanceSummary,
) -> SignalPerformanceResponse:
    return SignalPerformanceResponse(
        total_return=float(
            summary.total_return
        ),
        annualized_return=float(
            summary.annualized_return
        ),
        annualized_volatility=float(
            summary.annualized_volatility
        ),
        sharpe_ratio=float(
            summary.sharpe_ratio
        ),
        maximum_drawdown=float(
            summary.maximum_drawdown
        ),
    )