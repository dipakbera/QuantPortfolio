import pandas as pd

from quantportfolio.backtesting.results import (
    BacktestResult,
)
from quantportfolio.analytics.models import (
    TradingSummary,
)


def calculate_trading_summary(
    result: BacktestResult,
) -> TradingSummary:
    """
    Calculate a summary of portfolio trading activity.
    """
    if not isinstance(result, BacktestResult):
        raise ValueError(
            "Result must be a BacktestResult."
        )

    turnover = result.turnover

    transaction_costs = result.transaction_costs

    if turnover.empty:
        raise ValueError(
            "Turnover cannot be empty."
        )

    if transaction_costs.empty:
        raise ValueError(
            "Transaction costs cannot be empty."
        )

    return TradingSummary(
        total_turnover=float(turnover.sum()),
        average_turnover=float(turnover.mean()),
        total_transaction_costs=float(
            transaction_costs.sum()
        ),
    )