import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.portfolio.validation import (
    validate_portfolio_weights,
)
from quantportfolio.returns.models import ReturnData
from quantportfolio.backtesting.models import (
    HoldingPeriodResult,
    RebalanceWindow,
)


def calculate_holding_period_returns(
    return_data: ReturnData,
    portfolio_weights: PortfolioWeights,
    window: RebalanceWindow,
) -> pd.Series:
    """
    Calculate daily portfolio returns during one holding window.

    Portfolio weights are fixed for the entire holding period.
    """
    validate_portfolio_weights(portfolio_weights)

    required_columns = {"timestamp", "symbol", "return"}

    if not required_columns.issubset(return_data.frame.columns):
        raise ValueError(
            "Return data must contain timestamp, symbol, and return columns."
        )

    if not pd.api.types.is_numeric_dtype(
        return_data.frame["return"]
    ):
        raise ValueError(
            "Return data values must be numeric."
        )

    holding_returns = return_data.frame.loc[
        (
            return_data.frame["timestamp"]
            >= window.holding_start
        )
        & (
            return_data.frame["timestamp"]
            <= window.holding_end
        ),
        ["timestamp", "symbol", "return"],
    ].copy()

    if holding_returns.empty:
        raise ValueError(
            "Return data does not contain the holding period."
        )

    if holding_returns.duplicated(
        subset=["timestamp", "symbol"]
    ).any():
        raise ValueError(
            "Return data cannot contain duplicate timestamp-symbol pairs."
        )

    returns_by_symbol = holding_returns.pivot(
        index="timestamp",
        columns="symbol",
        values="return",
    ).sort_index()

    portfolio_asset_returns = returns_by_symbol.reindex(
        columns=portfolio_weights.weights.index,
    )

    if portfolio_asset_returns.isna().any().any():
        raise ValueError(
            "Holding period contains missing portfolio asset returns."
        )

    portfolio_returns = portfolio_asset_returns @ (
        portfolio_weights.weights
    )
    portfolio_returns.name = "portfolio_return"

    return portfolio_returns

def calculate_drifted_weights(
    return_data: ReturnData,
    portfolio_weights: PortfolioWeights,
) -> PortfolioWeights:
    """
    Calculate portfolio weights after asset returns have caused
    the initial target weights to drift.

    No trades are assumed during the supplied return period.

    For each asset:

        ending_value_i =
            starting_weight_i
            * product(1 + asset_return_i)

    The resulting asset values are then normalized so that the
    ending portfolio weights sum to one.
    """

    validate_portfolio_weights(
        portfolio_weights
    )

    required_columns = {
        "timestamp",
        "symbol",
        "return",
    }

    if not required_columns.issubset(
        return_data.frame.columns
    ):
        raise ValueError(
            "Return data must contain timestamp, "
            "symbol, and return columns."
        )

    if return_data.frame.empty:
        raise ValueError(
            "Return data cannot be empty."
        )

    if not pd.api.types.is_numeric_dtype(
        return_data.frame["return"]
    ):
        raise ValueError(
            "Return data values must be numeric."
        )

    if return_data.frame["return"].isna().any():
        raise ValueError(
            "Return data cannot contain missing values."
        )

    if (
        return_data.frame["return"]
        <= -1.0
    ).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    if return_data.frame.duplicated(
        subset=[
            "timestamp",
            "symbol",
        ]
    ).any():
        raise ValueError(
            "Return data cannot contain duplicate "
            "timestamp-symbol pairs."
        )

    returns_by_symbol = (
        return_data.frame
        .pivot(
            index="timestamp",
            columns="symbol",
            values="return",
        )
        .sort_index()
    )

    portfolio_asset_returns = (
        returns_by_symbol.reindex(
            columns=(
                portfolio_weights
                .weights
                .index
            )
        )
    )

    if (
        portfolio_asset_returns
        .isna()
        .any()
        .any()
    ):
        raise ValueError(
            "Return data contains missing portfolio "
            "asset returns."
        )

    growth_factors = (
        1.0
        + portfolio_asset_returns
    ).prod(axis=0)

    ending_values = (
        portfolio_weights.weights
        * growth_factors
    )

    total_value = float(
        ending_values.sum()
    )

    if total_value <= 0.0:
        raise ValueError(
            "Portfolio value after returns must "
            "remain positive."
        )

    drifted = (
        ending_values
        / total_value
    )

    drifted = drifted.reindex(
        portfolio_weights.weights.index
    )

    drifted.index.name = (
        portfolio_weights.weights.index.name
    )

    drifted.name = (
        portfolio_weights.weights.name
    )

    result = PortfolioWeights(
        weights=drifted.astype(float)
    )

    validate_portfolio_weights(
        result
    )

    return result

def calculate_holding_period_result(
    return_data: ReturnData,
    portfolio_weights: PortfolioWeights,
    window: RebalanceWindow,
) -> HoldingPeriodResult:
    """
    Calculate buy-and-hold portfolio returns and ending weights
    during one holding window.

    No trading occurs inside the holding period.

    At each timestamp:

        portfolio_return_t =
            current_weights.T @ asset_returns_t

    The portfolio weights then drift according to:

        ending_value_i =
            current_weight_i * (1 + asset_return_i)

        next_weight_i =
            ending_value_i / sum(ending_values)

    Therefore the return calculation and ending portfolio
    weights are generated from exactly the same mechanics.
    """

    validate_portfolio_weights(
        portfolio_weights
    )

    required_columns = {
        "timestamp",
        "symbol",
        "return",
    }

    if not required_columns.issubset(
        return_data.frame.columns
    ):
        raise ValueError(
            "Return data must contain timestamp, "
            "symbol, and return columns."
        )

    if not pd.api.types.is_numeric_dtype(
        return_data.frame["return"]
    ):
        raise ValueError(
            "Return data values must be numeric."
        )

    holding_frame = return_data.frame.loc[
        (
            return_data.frame["timestamp"]
            >= window.holding_start
        )
        & (
            return_data.frame["timestamp"]
            <= window.holding_end
        ),
        [
            "timestamp",
            "symbol",
            "return",
        ],
    ].copy()

    if holding_frame.empty:
        raise ValueError(
            "Return data does not contain the holding period."
        )

    if holding_frame["return"].isna().any():
        raise ValueError(
            "Holding period cannot contain missing returns."
        )

    if (
        holding_frame["return"]
        <= -1.0
    ).any():
        raise ValueError(
            "Returns must be greater than -1."
        )

    if holding_frame.duplicated(
        subset=[
            "timestamp",
            "symbol",
        ]
    ).any():
        raise ValueError(
            "Return data cannot contain duplicate "
            "timestamp-symbol pairs."
        )

    returns_by_symbol = (
        holding_frame
        .pivot(
            index="timestamp",
            columns="symbol",
            values="return",
        )
        .sort_index()
    )

    asset_returns = (
        returns_by_symbol.reindex(
            columns=(
                portfolio_weights
                .weights
                .index
            )
        )
    )

    if asset_returns.isna().any().any():
        raise ValueError(
            "Holding period contains missing "
            "portfolio asset returns."
        )

    current_weights = (
        portfolio_weights
        .weights
        .astype(float)
        .copy()
    )

    portfolio_return_values: list[float] = []

    for _, period_returns in asset_returns.iterrows():
        portfolio_return = float(
            current_weights
            @ period_returns
        )

        if portfolio_return <= -1.0:
            raise ValueError(
                "Portfolio return must be greater than -1."
            )

        portfolio_return_values.append(
            portfolio_return
        )

        ending_values = (
            current_weights
            * (
                1.0
                + period_returns
            )
        )

        total_value = float(
            ending_values.sum()
        )

        if total_value <= 0.0:
            raise ValueError(
                "Portfolio value after returns must "
                "remain positive."
            )

        current_weights = (
            ending_values
            / total_value
        )

    portfolio_returns = pd.Series(
        portfolio_return_values,
        index=asset_returns.index,
        name="portfolio_return",
        dtype=float,
    )

    current_weights = current_weights.reindex(
        portfolio_weights.weights.index
    )

    current_weights.index.name = (
        portfolio_weights.weights.index.name
    )

    current_weights.name = (
        portfolio_weights.weights.name
    )

    ending_weights = PortfolioWeights(
        weights=current_weights.astype(float)
    )

    validate_portfolio_weights(
        ending_weights
    )

    return HoldingPeriodResult(
        portfolio_returns=portfolio_returns,
        ending_weights=ending_weights,
    )