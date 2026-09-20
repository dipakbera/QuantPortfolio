from dataclasses import dataclass

import pandas as pd

from quantportfolio.signals.backtest import (
    SignalBacktestResult,
    backtest_signal_strategy,
)
from quantportfolio.signals.composite import (
    CompositeSignalResult,
    composite_signal,
)
from quantportfolio.signals.evaluation import (
    SignalStrategyEvaluation,
    evaluate_signal_backtest,
)
from quantportfolio.signals.history import (
    generate_composite_signal_history,
)
from quantportfolio.signals.models import (
    SignalResult,
)
from quantportfolio.signals.momentum import (
    rate_of_change_signal,
)
from quantportfolio.signals.relative_strength import (
    relative_strength_signal,
)
from quantportfolio.signals.trend import (
    moving_average_trend_signal,
)
from quantportfolio.signals.volatility import (
    relative_volatility_signal,
)


@dataclass(frozen=True)
class StockSignalAnalysis:
    trend: SignalResult
    momentum: SignalResult
    volatility: SignalResult
    relative_strength: SignalResult
    composite: CompositeSignalResult
    signal_history: pd.DataFrame
    backtest: SignalBacktestResult
    evaluation: SignalStrategyEvaluation


def analyze_stock_signal(
    prices: pd.Series,
    benchmark_prices: pd.Series,
    *,
    trend_window: int = 50,
    momentum_periods: int = 20,
    volatility_recent_window: int = 20,
    volatility_reference_window: int = 20,
    relative_strength_periods: int = 20,
    initial_capital: float = 1.0,
    transaction_cost_rate: float = 0.0,
    risk_free_rate: float = 0.0,
    observations_per_year: float = 252,
) -> StockSignalAnalysis:
    trend = moving_average_trend_signal(
        prices,
        window=trend_window,
    )

    momentum = rate_of_change_signal(
        prices,
        periods=momentum_periods,
    )

    volatility = relative_volatility_signal(
        prices,
        recent_window=volatility_recent_window,
        reference_window=volatility_reference_window,
    )

    relative_strength = relative_strength_signal(
        prices,
        benchmark_prices,
        periods=relative_strength_periods,
    )

    composite = composite_signal(
        trend=trend,
        momentum=momentum,
        volatility=volatility,
        relative_strength=relative_strength,
    )

    signal_history = generate_composite_signal_history(
        prices,
        benchmark_prices,
        trend_window=trend_window,
        momentum_periods=momentum_periods,
        volatility_recent_window=volatility_recent_window,
        volatility_reference_window=volatility_reference_window,
        relative_strength_periods=relative_strength_periods,
    )

    backtest = backtest_signal_strategy(
        prices,
        signal_history,
        initial_capital=initial_capital,
        transaction_cost_rate=transaction_cost_rate,
    )

    evaluation = evaluate_signal_backtest(
        backtest,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
    )

    return StockSignalAnalysis(
        trend=trend,
        momentum=momentum,
        volatility=volatility,
        relative_strength=relative_strength,
        composite=composite,
        signal_history=signal_history,
        backtest=backtest,
        evaluation=evaluation,
    )