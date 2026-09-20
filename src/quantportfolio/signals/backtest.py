from dataclasses import dataclass

import pandas as pd

from quantportfolio.signals.composite import (
    InvestmentIndication,
)


@dataclass(frozen=True)
class SignalBacktestResult:
    portfolio_returns: pd.Series
    portfolio_value: pd.Series
    exposure: pd.Series
    turnover: pd.Series
    transaction_costs: pd.Series
    buy_and_hold_value: pd.Series


def backtest_signal_strategy(
    prices: pd.Series,
    signal_history: pd.DataFrame,
    *,
    initial_capital: float = 1.0,
    transaction_cost_rate: float = 0.0,
) -> SignalBacktestResult:
    if not isinstance(prices, pd.Series):
        raise TypeError("prices must be a pandas Series.")

    if not isinstance(signal_history, pd.DataFrame):
        raise TypeError(
            "signal_history must be a pandas DataFrame."
        )

    if "indication" not in signal_history.columns:
        raise ValueError(
            "signal_history must contain an "
            "'indication' column."
        )

    if initial_capital <= 0:
        raise ValueError(
            "initial_capital must be greater than zero."
        )

    if transaction_cost_rate < 0:
        raise ValueError(
            "transaction_cost_rate cannot be negative."
        )

    clean_prices = pd.to_numeric(
        prices,
        errors="coerce",
    ).dropna()

    aligned = pd.concat(
        [
            clean_prices.rename("price"),
            signal_history["indication"],
        ],
        axis=1,
        join="inner",
    ).dropna()

    if aligned.empty:
        empty = pd.Series(dtype=float)

        return SignalBacktestResult(
            portfolio_returns=empty.copy(),
            portfolio_value=empty.copy(),
            exposure=empty.copy(),
            turnover=empty.copy(),
            transaction_costs=empty.copy(),
            buy_and_hold_value=empty.copy(),
        )

    if len(aligned) == 1:
        index = aligned.index

        zeros = pd.Series(
            0.0,
            index=index,
            dtype=float,
        )

        values = pd.Series(
            initial_capital,
            index=index,
            dtype=float,
        )

        return SignalBacktestResult(
            portfolio_returns=zeros.copy(),
            portfolio_value=values.copy(),
            exposure=zeros.copy(),
            turnover=zeros.copy(),
            transaction_costs=zeros.copy(),
            buy_and_hold_value=values.copy(),
        )

    indications = aligned["indication"]

    portfolio_value = pd.Series(
        index=aligned.index,
        dtype=float,
    )

    portfolio_returns = pd.Series(
        0.0,
        index=aligned.index,
        dtype=float,
    )

    exposure = pd.Series(
        0.0,
        index=aligned.index,
        dtype=float,
    )

    turnover = pd.Series(
        0.0,
        index=aligned.index,
        dtype=float,
    )

    transaction_costs = pd.Series(
        0.0,
        index=aligned.index,
        dtype=float,
    )

    portfolio_value.iloc[0] = initial_capital

    current_value = float(initial_capital)
    current_exposure = 0.0

    for position in range(len(aligned) - 1):
        indication = indications.iloc[position]

        if indication == InvestmentIndication.ACCUMULATE.value:
            target_exposure = 1.0

        elif indication == InvestmentIndication.REDUCE.value:
            target_exposure = 0.0

        elif indication == InvestmentIndication.NO_SIGNAL.value:
            target_exposure = 0.0

        elif indication == InvestmentIndication.HOLD.value:
            target_exposure = current_exposure

        else:
            raise ValueError(
                f"Unknown investment indication: "
                f"{indication!r}."
            )

        current_turnover = abs(
            target_exposure - current_exposure
        )

        cost = (
            current_value
            * current_turnover
            * transaction_cost_rate
        )

        turnover.iloc[position] = current_turnover
        transaction_costs.iloc[position] = cost

        value_after_cost = current_value - cost

        current_price = float(
            aligned["price"].iloc[position]
        )

        next_price = float(
            aligned["price"].iloc[position + 1]
        )

        asset_return = (
            next_price / current_price
        ) - 1.0

        next_value = value_after_cost * (
            1.0
            + target_exposure * asset_return
        )

        portfolio_returns.iloc[position + 1] = (
            next_value / current_value
        ) - 1.0

        portfolio_value.iloc[position + 1] = (
            next_value
        )

        exposure.iloc[position] = target_exposure

        current_value = next_value
        current_exposure = target_exposure

    # The final historical signal cannot affect a future
    # return because no next observation exists.
    exposure.iloc[-1] = current_exposure

    first_price = float(
        aligned["price"].iloc[0]
    )

    buy_and_hold_value = (
        aligned["price"] / first_price
    ) * initial_capital

    return SignalBacktestResult(
        portfolio_returns=portfolio_returns,
        portfolio_value=portfolio_value,
        exposure=exposure,
        turnover=turnover,
        transaction_costs=transaction_costs,
        buy_and_hold_value=buy_and_hold_value,
    )