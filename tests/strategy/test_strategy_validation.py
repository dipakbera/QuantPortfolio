import pandas as pd
import pytest

from quantportfolio.portfolio.models import PortfolioWeights
from quantportfolio.returns.models import ReturnData
from quantportfolio.strategy.models import StrategyConfig
from quantportfolio.strategy.validation import (
    validate_estimation_data,
    validate_strategy_config,
    validate_strategy_output,
)


def _build_valid_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=2,
        freq="B",
    )

    return ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[0],
                    timestamps[1],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    0.01,
                    0.02,
                ],
            }
        )
    )


def _build_valid_config() -> StrategyConfig:
    return StrategyConfig(
        min_weight=0.0,
        max_weight=1.0,
        risk_free_rate=0.0,
    )


def test_validate_estimation_data_accepts_valid_data():
    estimation_data = _build_valid_return_data()

    result = validate_estimation_data(
        estimation_data
    )

    assert result is None


def test_validate_estimation_data_rejects_wrong_type():
    with pytest.raises(
        ValueError,
        match="ReturnData instance",
    ):
        validate_estimation_data(
            pd.DataFrame()
        )


def test_validate_estimation_data_rejects_missing_timestamp():
    data = _build_valid_return_data()

    data.frame.drop(
        columns=["timestamp"],
        inplace=True,
    )

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_missing_symbol_column():
    data = _build_valid_return_data()

    data.frame.drop(
        columns=["symbol"],
        inplace=True,
    )

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_missing_return_column():
    data = _build_valid_return_data()

    data.frame.drop(
        columns=["return"],
        inplace=True,
    )

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_empty_data():
    data = ReturnData(
        frame=pd.DataFrame(
            columns=[
                "timestamp",
                "symbol",
                "return",
            ]
        )
    )

    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_missing_symbols():
    data = _build_valid_return_data()

    data.frame.loc[
        data.frame.index[0],
        "symbol",
    ] = None

    with pytest.raises(
        ValueError,
        match="missing symbols",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_missing_returns():
    data = _build_valid_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = None

    with pytest.raises(
        ValueError,
        match="missing returns",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_non_numeric_returns():
    data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": pd.date_range(
                    "2024-01-01",
                    periods=2,
                    freq="B",
                ),
                "symbol": [
                    "AAPL",
                    "MSFT",
                ],
                "return": [
                    "0.01",
                    "0.02",
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="Returns must be numeric",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_infinite_returns():
    data = _build_valid_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = float("inf")

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        validate_estimation_data(data)


def test_validate_estimation_data_rejects_negative_infinite_returns():
    data = _build_valid_return_data()

    data.frame.loc[
        data.frame.index[0],
        "return",
    ] = float("-inf")

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        validate_estimation_data(data)


def test_validate_strategy_config_accepts_valid_config():
    config = _build_valid_config()

    result = validate_strategy_config(config)

    assert result is None


def test_validate_strategy_config_accepts_fractional_weights():
    config = StrategyConfig(
        min_weight=0.10,
        max_weight=0.40,
        risk_free_rate=0.05,
    )

    result = validate_strategy_config(config)

    assert result is None


def test_validate_strategy_config_rejects_non_numeric_min_weight():
    config = StrategyConfig(
        min_weight="0.0",
        max_weight=1.0,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="Minimum weight must be numeric",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_boolean_min_weight():
    config = StrategyConfig(
        min_weight=False,
        max_weight=1.0,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="Minimum weight must be numeric",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_non_finite_min_weight():
    config = StrategyConfig(
        min_weight=float("inf"),
        max_weight=1.0,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="Minimum weight must be finite",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_negative_min_weight():
    config = StrategyConfig(
        min_weight=-0.01,
        max_weight=1.0,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="cannot be negative",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_non_numeric_max_weight():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight="1.0",
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="Maximum weight must be numeric",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_boolean_max_weight():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=True,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="Maximum weight must be numeric",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_non_finite_max_weight():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=float("inf"),
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="Maximum weight must be finite",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_max_weight_above_one():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=1.01,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="cannot exceed 1",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_min_weight_above_max_weight():
    config = StrategyConfig(
        min_weight=0.60,
        max_weight=0.40,
        risk_free_rate=0.0,
    )

    with pytest.raises(
        ValueError,
        match="cannot exceed maximum weight",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_non_numeric_risk_free_rate():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=1.0,
        risk_free_rate="0.05",
    )

    with pytest.raises(
        ValueError,
        match="Risk-free rate must be numeric",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_boolean_risk_free_rate():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=1.0,
        risk_free_rate=False,
    )

    with pytest.raises(
        ValueError,
        match="Risk-free rate must be numeric",
    ):
        validate_strategy_config(config)


def test_validate_strategy_config_rejects_non_finite_risk_free_rate():
    config = StrategyConfig(
        min_weight=0.0,
        max_weight=1.0,
        risk_free_rate=float("inf"),
    )

    with pytest.raises(
        ValueError,
        match="Risk-free rate must be finite",
    ):
        validate_strategy_config(config)


def test_validate_strategy_output_accepts_valid_weights():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.50, 0.50],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    result = validate_strategy_output(
        portfolio_weights
    )

    assert result is None


def test_validate_strategy_output_rejects_weights_not_summing_to_one():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.40, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="must sum to 1",
    ):
        validate_strategy_output(
            portfolio_weights
        )


def test_validate_strategy_output_rejects_zero_sum_weights():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.0, 0.0],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    with pytest.raises(
        ValueError,
        match="must sum to 1",
    ):
        validate_strategy_output(
            portfolio_weights
        )


def test_validate_strategy_output_accepts_single_asset_portfolio():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [1.0],
            index=["AAPL"],
            dtype=float,
        )
    )

    result = validate_strategy_output(
        portfolio_weights
    )

    assert result is None

@pytest.mark.parametrize(
    "observations_per_year",
    [
        0,
        -1,
        -252,
    ],
)
def test_validate_strategy_config_rejects_non_positive_observations_per_year(
    observations_per_year,
):
    config = StrategyConfig(
        observations_per_year=(
            observations_per_year
        )
    )

    with pytest.raises(
        ValueError,
        match="positive",
    ):
        validate_strategy_config(
            config
        )


@pytest.mark.parametrize(
    "observations_per_year",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_validate_strategy_config_rejects_non_finite_observations_per_year(
    observations_per_year,
):
    config = StrategyConfig(
        observations_per_year=(
            observations_per_year
        )
    )

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        validate_strategy_config(
            config
        )


def test_validate_strategy_config_rejects_boolean_observations_per_year():
    config = StrategyConfig(
        observations_per_year=True
    )

    with pytest.raises(
        ValueError,
        match="numeric",
    ):
        validate_strategy_config(
            config
        )

def test_validate_strategy_config_accepts_positive_observations_per_year():
    config = StrategyConfig(
        observations_per_year=252
    )

    validate_strategy_config(
        config
)