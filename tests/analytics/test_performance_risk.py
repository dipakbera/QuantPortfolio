import pandas as pd
import pytest

from quantportfolio.analytics.risk import (
    calculate_annualized_volatility,
    calculate_sharpe_ratio,
)


def test_annualized_volatility_uses_sample_standard_deviation():
    returns = pd.Series(
        [0.01, 0.02, 0.03, 0.04],
    )

    result = calculate_annualized_volatility(
        returns,
        observations_per_year=252,
    )

    expected = (
        returns.std(ddof=1)
        * (252 ** 0.5)
    )

    assert result == pytest.approx(expected)


def test_annualized_volatility_accepts_custom_frequency():
    returns = pd.Series(
        [0.01, 0.02, 0.03, 0.04],
    )

    result = calculate_annualized_volatility(
        returns,
        observations_per_year=12,
    )

    expected = (
        returns.std(ddof=1)
        * (12 ** 0.5)
    )

    assert result == pytest.approx(expected)


def test_annualized_volatility_rejects_empty_returns():
    returns = pd.Series(dtype=float)

    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        calculate_annualized_volatility(returns)


def test_annualized_volatility_rejects_missing_returns():
    returns = pd.Series(
        [0.01, None, 0.03],
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="missing",
    ):
        calculate_annualized_volatility(returns)


def test_annualized_volatility_rejects_non_finite_returns():
    returns = pd.Series(
        [0.01, float("inf"), 0.03],
    )

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        calculate_annualized_volatility(returns)


def test_annualized_volatility_rejects_single_observation():
    returns = pd.Series([0.01])

    with pytest.raises(
        ValueError,
        match="at least two",
    ):
        calculate_annualized_volatility(returns)


def test_annualized_volatility_rejects_invalid_frequency():
    returns = pd.Series(
        [0.01, 0.02],
    )

    with pytest.raises(
        ValueError,
        match="positive",
    ):
        calculate_annualized_volatility(
            returns,
            observations_per_year=0,
        )


def test_sharpe_ratio_with_zero_risk_free_rate():
    returns = pd.Series(
        [0.01, 0.02, 0.015, 0.025],
    )

    volatility = calculate_annualized_volatility(
        returns,
        observations_per_year=252,
    )

    annualized_return = (
        (1.0 + returns).prod()
        ** (252 / len(returns))
        - 1.0
    )

    expected = annualized_return / volatility

    result = calculate_sharpe_ratio(
        returns,
        risk_free_rate=0.0,
        observations_per_year=252,
    )

    assert result == pytest.approx(expected)


def test_sharpe_ratio_subtracts_risk_free_rate():
    returns = pd.Series(
        [0.01, 0.02, 0.015, 0.025],
    )

    volatility = calculate_annualized_volatility(
        returns,
        observations_per_year=252,
    )

    annualized_return = (
        (1.0 + returns).prod()
        ** (252 / len(returns))
        - 1.0
    )

    expected = (
        annualized_return - 0.05
    ) / volatility

    result = calculate_sharpe_ratio(
        returns,
        risk_free_rate=0.05,
        observations_per_year=252,
    )

    assert result == pytest.approx(expected)


def test_sharpe_ratio_rejects_zero_volatility():
    returns = pd.Series(
        [0.01, 0.01, 0.01, 0.01],
    )

    with pytest.raises(
        ValueError,
        match="volatility is zero",
    ):
        calculate_sharpe_ratio(returns)


def test_sharpe_ratio_rejects_invalid_risk_free_rate():
    returns = pd.Series(
        [0.01, 0.02],
    )

    with pytest.raises(
        ValueError,
        match="finite",
    ):
        calculate_sharpe_ratio(
            returns,
            risk_free_rate=float("inf"),
        )


def test_sharpe_ratio_rejects_invalid_frequency():
    returns = pd.Series(
        [0.01, 0.02],
    )

    with pytest.raises(
        ValueError,
        match="positive",
    ):
        calculate_sharpe_ratio(
            returns,
            observations_per_year=0,
        )