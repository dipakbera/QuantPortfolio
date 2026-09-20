from dataclasses import dataclass

import pandas as pd

from quantportfolio.analytics.performance import (
    calculate_annualized_return,
    calculate_maximum_drawdown,
    calculate_total_return,
)
from quantportfolio.analytics.risk import (
    calculate_annualized_volatility,
    calculate_sharpe_ratio,
)
from quantportfolio.signals.backtest import (
    SignalBacktestResult,
)


@dataclass(frozen=True)
class SignalPerformanceSummary:
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    maximum_drawdown: float


@dataclass(frozen=True)
class SignalStrategyEvaluation:
    strategy: SignalPerformanceSummary
    buy_and_hold: SignalPerformanceSummary


def evaluate_signal_backtest(
    result: SignalBacktestResult,
    *,
    risk_free_rate: float = 0.0,
    observations_per_year: float = 252,
) -> SignalStrategyEvaluation:
    if not isinstance(result, SignalBacktestResult):
        raise TypeError(
            "result must be a SignalBacktestResult."
        )

    if result.portfolio_value.empty:
        raise ValueError(
            "Cannot evaluate an empty signal backtest."
        )

    strategy_summary = _calculate_summary(
        returns=result.portfolio_returns,
        portfolio_value=result.portfolio_value,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
    )

    buy_and_hold_returns = _calculate_returns(
        result.buy_and_hold_value
    )

    buy_and_hold_summary = _calculate_summary(
        returns=buy_and_hold_returns,
        portfolio_value=result.buy_and_hold_value,
        risk_free_rate=risk_free_rate,
        observations_per_year=observations_per_year,
    )

    return SignalStrategyEvaluation(
        strategy=strategy_summary,
        buy_and_hold=buy_and_hold_summary,
    )


def _calculate_returns(
    portfolio_value: pd.Series,
) -> pd.Series:
    returns = (
        portfolio_value
        / portfolio_value.shift(1)
        - 1.0
    )

    return returns.fillna(0.0)


def _calculate_summary(
    *,
    returns: pd.Series,
    portfolio_value: pd.Series,
    risk_free_rate: float,
    observations_per_year: float,
) -> SignalPerformanceSummary:
    return SignalPerformanceSummary(
        total_return=calculate_total_return(
            returns
        ),
        annualized_return=calculate_annualized_return(
            returns,
            observations_per_year=observations_per_year,
        ),
        annualized_volatility=calculate_annualized_volatility(
            returns,
            observations_per_year=observations_per_year,
        ),
        sharpe_ratio=calculate_sharpe_ratio(
            returns,
            risk_free_rate=risk_free_rate,
            observations_per_year=observations_per_year,
        ),
        maximum_drawdown=calculate_maximum_drawdown(
            portfolio_value
        ),
    )