import pandas as pd
import pytest

from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.strategy.returns import (
    build_complete_return_matrix,
)


def _build_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
    )

    return ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[1],
                    timestamps[1],
                    timestamps[0],
                    timestamps[0],
                    timestamps[2],
                    timestamps[2],
                ],
                "symbol": [
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                    "MSFT",
                    "AAPL",
                ],
                "return": [
                    0.02,
                    0.01,
                    0.03,
                    0.02,
                    0.01,
                    0.04,
                ],
            }
        )
    )


def test_build_complete_return_matrix_returns_dataframe():
    result = build_complete_return_matrix(
        _build_return_data()
    )

    assert isinstance(
        result,
        pd.DataFrame,
    )


def test_build_complete_return_matrix_sorts_timestamps():
    result = build_complete_return_matrix(
        _build_return_data()
    )

    assert result.index.is_monotonic_increasing


def test_build_complete_return_matrix_uses_deterministic_symbol_order():
    result = build_complete_return_matrix(
        _build_return_data()
    )

    assert list(result.columns) == [
        "AAPL",
        "MSFT",
    ]


def test_build_complete_return_matrix_preserves_values():
    result = build_complete_return_matrix(
        _build_return_data()
    )

    assert result.loc[
        pd.Timestamp("2024-01-01"),
        "AAPL",
    ] == pytest.approx(0.02)

    assert result.loc[
        pd.Timestamp("2024-01-01"),
        "MSFT",
    ] == pytest.approx(0.03)


def test_build_complete_return_matrix_rejects_incomplete_matrix():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=2,
        freq="B",
    )

    data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[0],
                    timestamps[0],
                    timestamps[1],
                ],
                "symbol": [
                    "AAPL",
                    "MSFT",
                    "AAPL",
                ],
                "return": [
                    0.01,
                    0.02,
                    0.03,
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="Return matrix contains missing values",
    ):
        build_complete_return_matrix(
            data
        )