import pandas as pd
import pytest

from quantportfolio.backtesting.capital import (
    calculate_net_portfolio_returns,
    calculate_portfolio_value,
    calculate_portfolio_value_with_transaction_costs,
)


def _build_portfolio_returns() -> pd.Series:
    return pd.Series(
        [
            0.10,
            0.05,
            -0.02,
        ],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp(
                    "2024-01-02",
                    tz="UTC",
                ),
                pd.Timestamp(
                    "2024-01-03",
                    tz="UTC",
                ),
                pd.Timestamp(
                    "2024-01-04",
                    tz="UTC",
                ),
            ],
            name="timestamp",
        ),
        name="portfolio_return",
        dtype=float,
    )


def test_net_returns_equal_gross_returns_when_costs_are_zero():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    transaction_costs = pd.Series(
        [0.0],
        index=pd.DatetimeIndex(
            [
                portfolio_returns.index[0],
            ],
            name="timestamp",
        ),
        name="transaction_cost",
        dtype=float,
    )

    result = calculate_net_portfolio_returns(
        portfolio_returns,
        transaction_costs,
    )

    expected = portfolio_returns.copy()
    expected.name = "net_portfolio_return"

    pd.testing.assert_series_equal(
        result,
        expected,
    )


def test_net_return_applies_transaction_cost_before_gross_return():
    portfolio_returns = pd.Series(
        [0.10],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp(
                    "2024-01-02",
                    tz="UTC",
                )
            ],
            name="timestamp",
        ),
        name="portfolio_return",
        dtype=float,
    )

    transaction_costs = pd.Series(
        [0.001],
        index=portfolio_returns.index,
        name="transaction_cost",
        dtype=float,
    )

    result = calculate_net_portfolio_returns(
        portfolio_returns,
        transaction_costs,
    )

    expected_net_return = (
        (1.0 - 0.001)
        * (1.0 + 0.10)
        - 1.0
    )

    assert result.iloc[0] == pytest.approx(
        expected_net_return
    )


def test_net_returns_apply_cost_only_on_matching_timestamps():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    transaction_costs = pd.Series(
        [0.001],
        index=pd.DatetimeIndex(
            [
                portfolio_returns.index[0],
            ],
            name="timestamp",
        ),
        name="transaction_cost",
        dtype=float,
    )

    result = calculate_net_portfolio_returns(
        portfolio_returns,
        transaction_costs,
    )

    assert result.iloc[0] == pytest.approx(
        (1.0 - 0.001)
        * (1.0 + 0.10)
        - 1.0
    )

    assert result.iloc[1] == pytest.approx(
        0.05
    )

    assert result.iloc[2] == pytest.approx(
        -0.02
    )


def test_net_returns_apply_multiple_rebalance_costs():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    transaction_costs = pd.Series(
        [
            0.001,
            0.002,
        ],
        index=pd.DatetimeIndex(
            [
                portfolio_returns.index[0],
                portfolio_returns.index[2],
            ],
            name="timestamp",
        ),
        name="transaction_cost",
        dtype=float,
    )

    result = calculate_net_portfolio_returns(
        portfolio_returns,
        transaction_costs,
    )

    assert result.iloc[0] == pytest.approx(
        (1.0 - 0.001)
        * (1.0 + 0.10)
        - 1.0
    )

    assert result.iloc[1] == pytest.approx(
        0.05
    )

    assert result.iloc[2] == pytest.approx(
        (1.0 - 0.002)
        * (1.0 - 0.02)
        - 1.0
    )


def test_net_returns_preserve_portfolio_return_index():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    transaction_costs = pd.Series(
        [0.001],
        index=pd.DatetimeIndex(
            [
                portfolio_returns.index[0],
            ],
            name="timestamp",
        ),
        name="transaction_cost",
        dtype=float,
    )

    result = calculate_net_portfolio_returns(
        portfolio_returns,
        transaction_costs,
    )

    pd.testing.assert_index_equal(
        result.index,
        portfolio_returns.index,
    )


def test_net_returns_have_canonical_name():
    result = calculate_net_portfolio_returns(
        _build_portfolio_returns(),
        pd.Series(
            dtype=float,
            name="transaction_cost",
        ),
    )

    assert result.name == (
        "net_portfolio_return"
    )


def test_net_returns_compound_to_same_value_as_transaction_cost_value_path():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    transaction_costs = pd.Series(
        [
            0.001,
            0.002,
        ],
        index=pd.DatetimeIndex(
            [
                portfolio_returns.index[0],
                portfolio_returns.index[2],
            ],
            name="timestamp",
        ),
        name="transaction_cost",
        dtype=float,
    )

    net_returns = (
        calculate_net_portfolio_returns(
            portfolio_returns,
            transaction_costs,
        )
    )

    value_from_net_returns = (
        calculate_portfolio_value(
            net_returns,
            initial_capital=1_000.0,
        )
    )

    value_from_transaction_cost_path = (
        calculate_portfolio_value_with_transaction_costs(
            portfolio_returns,
            initial_capital=1_000.0,
            transaction_costs=transaction_costs,
        )
    )

    pd.testing.assert_series_equal(
        value_from_net_returns,
        value_from_transaction_cost_path,
    )


def test_net_returns_reject_non_series_portfolio_returns():
    with pytest.raises(
        ValueError,
        match="Portfolio returns must be a pandas Series",
    ):
        calculate_net_portfolio_returns(
            [0.01, 0.02],
            pd.Series(
                dtype=float,
            ),
        )


def test_net_returns_reject_empty_portfolio_returns():
    portfolio_returns = pd.Series(
        dtype=float,
        name="portfolio_return",
    )

    with pytest.raises(
        ValueError,
        match="Portfolio returns cannot be empty",
    ):
        calculate_net_portfolio_returns(
            portfolio_returns,
            pd.Series(
                dtype=float,
            ),
        )


def test_net_returns_reject_missing_portfolio_returns():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    portfolio_returns.iloc[0] = None

    with pytest.raises(
        ValueError,
        match="Portfolio returns cannot contain missing values",
    ):
        calculate_net_portfolio_returns(
            portfolio_returns,
            pd.Series(
                dtype=float,
            ),
        )


def test_net_returns_reject_non_finite_portfolio_returns():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    portfolio_returns.iloc[0] = float(
        "inf"
    )

    with pytest.raises(
        ValueError,
        match="Portfolio returns must contain only finite values",
    ):
        calculate_net_portfolio_returns(
            portfolio_returns,
            pd.Series(
                dtype=float,
            ),
        )


def test_net_returns_reject_non_series_transaction_costs():
    with pytest.raises(
        ValueError,
        match="Transaction costs must be a pandas Series",
    ):
        calculate_net_portfolio_returns(
            _build_portfolio_returns(),
            [0.001],
        )


def test_net_returns_reject_missing_transaction_costs():
    transaction_costs = pd.Series(
        [None],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp(
                    "2024-01-02",
                    tz="UTC",
                )
            ]
        ),
    )

    with pytest.raises(
        ValueError,
        match="Transaction costs cannot contain missing values",
    ):
        calculate_net_portfolio_returns(
            _build_portfolio_returns(),
            transaction_costs,
        )


def test_net_returns_reject_negative_transaction_cost():
    transaction_costs = pd.Series(
        [-0.001],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp(
                    "2024-01-02",
                    tz="UTC",
                )
            ]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Transaction costs cannot be negative",
    ):
        calculate_net_portfolio_returns(
            _build_portfolio_returns(),
            transaction_costs,
        )


def test_net_returns_reject_transaction_cost_above_one():
    transaction_costs = pd.Series(
        [1.001],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp(
                    "2024-01-02",
                    tz="UTC",
                )
            ]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Transaction costs cannot exceed 1",
    ):
        calculate_net_portfolio_returns(
            _build_portfolio_returns(),
            transaction_costs,
        )


def test_net_returns_reject_transaction_cost_timestamp_outside_return_series():
    portfolio_returns = (
        _build_portfolio_returns()
    )

    transaction_costs = pd.Series(
        [0.001],
        index=pd.DatetimeIndex(
            [
                pd.Timestamp(
                    "2030-01-01",
                    tz="UTC",
                )
            ]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Transaction cost timestamps must exist",
    ):
        calculate_net_portfolio_returns(
            portfolio_returns,
            transaction_costs,
        )


def test_net_returns_reject_duplicate_transaction_cost_timestamps():
    timestamp = pd.Timestamp(
        "2024-01-02",
        tz="UTC",
    )

    transaction_costs = pd.Series(
        [
            0.001,
            0.002,
        ],
        index=pd.DatetimeIndex(
            [
                timestamp,
                timestamp,
            ]
        ),
        dtype=float,
    )

    with pytest.raises(
        ValueError,
        match="Transaction cost timestamps must be unique",
    ):
        calculate_net_portfolio_returns(
            _build_portfolio_returns(),
            transaction_costs,
        )