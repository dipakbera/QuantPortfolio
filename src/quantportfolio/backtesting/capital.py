import math
from numbers import Real

import pandas as pd

def apply_transaction_cost(
    capital: float,
    transaction_cost: float,
) -> float:
    """
    Apply a transaction cost to portfolio capital.

    Transaction cost is expressed as a fraction of portfolio value.

        V_after = V_before * (1 - transaction_cost)

    Transaction cost must be between 0 and 1 inclusive.
    """
    if (
        not isinstance(capital, Real)
        or isinstance(capital, bool)
        or not math.isfinite(capital)
        or capital <= 0
    ):
        raise ValueError(
            "Capital must be a positive finite numeric value."
        )

    if (
        not isinstance(transaction_cost, Real)
        or isinstance(transaction_cost, bool)
        or not math.isfinite(transaction_cost)
        or transaction_cost < 0
        or transaction_cost > 1
    ):
        raise ValueError(
            "Transaction cost must be between 0 and 1."
        )

    return float(
        capital * (1.0 - transaction_cost)
    )


def calculate_portfolio_value(
    portfolio_returns: pd.Series,
    initial_capital: float,
) -> pd.Series:
    """
    Calculate the compounded portfolio value from portfolio returns.

    The first return observation is applied to the initial capital.

    For each observation:

        V_t = V_(t-1) * (1 + r_t)

    Missing and non-finite return observations are rejected rather
    than silently repaired.
    """
    if (
        not isinstance(initial_capital, Real)
        or isinstance(initial_capital, bool)
        or not math.isfinite(initial_capital)
        or initial_capital <= 0
    ):
        raise ValueError(
            "Initial capital must be a positive finite numeric value."
        )

    if not isinstance(portfolio_returns, pd.Series):
        raise ValueError(
            "Portfolio returns must be a pandas Series."
        )

    if portfolio_returns.empty:
        raise ValueError(
            "Portfolio returns cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        portfolio_returns
    ):
        raise ValueError(
            "Portfolio returns must be numeric."
        )

    if portfolio_returns.isna().any():
        raise ValueError(
            "Portfolio returns cannot contain missing values."
        )

    if not portfolio_returns.map(math.isfinite).all():
        raise ValueError(
            "Portfolio returns must contain only finite values."
        )

    portfolio_value = (
        initial_capital
        * (1.0 + portfolio_returns).cumprod()
    )

    portfolio_value.name = "portfolio_value"

    return portfolio_value

def calculate_portfolio_value_with_transaction_costs(
    portfolio_returns: pd.Series,
    initial_capital: float,
    transaction_costs: pd.Series,
) -> pd.Series:
    """
    Calculate portfolio value while applying transaction costs
    at the corresponding rebalance timestamps.

    Transaction costs are expressed as fractions of capital and
    are applied before the return observed at the same timestamp.
    """
    if not isinstance(transaction_costs, pd.Series):
        raise ValueError(
            "Transaction costs must be a pandas Series."
        )

    if transaction_costs.isna().any():
        raise ValueError(
            "Transaction costs cannot contain missing values."
        )

    if not pd.api.types.is_numeric_dtype(transaction_costs):
        raise ValueError(
            "Transaction costs must be numeric."
        )

    if not transaction_costs.map(math.isfinite).all():
        raise ValueError(
            "Transaction costs must contain only finite values."
        )

    if (transaction_costs < 0).any():
        raise ValueError(
            "Transaction costs cannot be negative."
        )

    if (transaction_costs > 1).any():
        raise ValueError(
            "Transaction costs cannot exceed 1."
        )

    # Reuse the established validation for the return series
    if (
        not isinstance(initial_capital, Real)
        or isinstance(initial_capital, bool)
        or not math.isfinite(initial_capital)
        or initial_capital <= 0
    ):
        raise ValueError(
            "Initial capital must be a positive finite numeric value."
        )

    if not isinstance(portfolio_returns, pd.Series):
        raise ValueError(
            "Portfolio returns must be a pandas Series."
        )

    if portfolio_returns.empty:
        raise ValueError(
            "Portfolio returns cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(portfolio_returns):
        raise ValueError(
            "Portfolio returns must be numeric."
        )

    if portfolio_returns.isna().any():
        raise ValueError(
            "Portfolio returns cannot contain missing values."
        )

    if not portfolio_returns.map(math.isfinite).all():
        raise ValueError(
            "Portfolio returns must contain only finite values."
        )

    capital = float(initial_capital)
    values: list[float] = []

    for timestamp, portfolio_return in portfolio_returns.items():
        if timestamp in transaction_costs.index:
            capital = apply_transaction_cost(
                capital,
                float(transaction_costs.loc[timestamp]),
            )

        capital *= 1.0 + float(portfolio_return)
        values.append(capital)

    portfolio_value = pd.Series(
        values,
        index=portfolio_returns.index,
        name="portfolio_value",
    )

    return portfolio_value

def calculate_net_portfolio_returns(
    portfolio_returns: pd.Series,
    transaction_costs: pd.Series,
) -> pd.Series:
    """
    Calculate portfolio returns net of transaction costs.

    Transaction costs are expressed as fractions of portfolio
    capital and are applied before the gross portfolio return
    observed at the same timestamp.

    At a transaction-cost timestamp:

        net_return =
            (1 - transaction_cost)
            * (1 + gross_return)
            - 1

    At all other timestamps:

        net_return = gross_return

    The resulting return series compounds to the same portfolio
    value produced by
    calculate_portfolio_value_with_transaction_costs().
    """

    if not isinstance(
        portfolio_returns,
        pd.Series,
    ):
        raise ValueError(
            "Portfolio returns must be a pandas Series."
        )

    if portfolio_returns.empty:
        raise ValueError(
            "Portfolio returns cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        portfolio_returns
    ):
        raise ValueError(
            "Portfolio returns must be numeric."
        )

    if portfolio_returns.isna().any():
        raise ValueError(
            "Portfolio returns cannot contain missing values."
        )

    if not portfolio_returns.map(
        math.isfinite
    ).all():
        raise ValueError(
            "Portfolio returns must contain only finite values."
        )

    if not isinstance(
        transaction_costs,
        pd.Series,
    ):
        raise ValueError(
            "Transaction costs must be a pandas Series."
        )

    if transaction_costs.isna().any():
        raise ValueError(
            "Transaction costs cannot contain missing values."
        )

    if not pd.api.types.is_numeric_dtype(
        transaction_costs
    ):
        raise ValueError(
            "Transaction costs must be numeric."
        )

    if not transaction_costs.map(
        math.isfinite
    ).all():
        raise ValueError(
            "Transaction costs must contain only finite values."
        )

    if (
        transaction_costs < 0.0
    ).any():
        raise ValueError(
            "Transaction costs cannot be negative."
        )

    if (
        transaction_costs > 1.0
    ).any():
        raise ValueError(
            "Transaction costs cannot exceed 1."
        )

    if transaction_costs.index.has_duplicates:
        raise ValueError(
            "Transaction cost timestamps must be unique."
        )

    if not transaction_costs.index.isin(
        portfolio_returns.index
    ).all():
        raise ValueError(
            "Transaction cost timestamps must exist "
            "in the portfolio return series."
        )

    net_returns = (
        portfolio_returns
        .astype(float)
        .copy()
    )

    for timestamp, transaction_cost in (
        transaction_costs.items()
    ):
        gross_return = float(
            portfolio_returns.loc[
                timestamp
            ]
        )

        net_returns.loc[
            timestamp
        ] = (
            (
                1.0
                - float(transaction_cost)
            )
            * (
                1.0
                + gross_return
            )
            - 1.0
        )

    net_returns.name = (
        "net_portfolio_return"
    )

    return net_returns