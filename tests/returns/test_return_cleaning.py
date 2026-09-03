import pandas as pd
import pytest

from quantportfolio.returns.cleaning import (
    clean_initial_return_gaps,
)
from quantportfolio.returns.models import (
    ReturnData,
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
                    timestamps[0],
                    timestamps[1],
                    timestamps[2],
                    timestamps[0],
                    timestamps[1],
                    timestamps[2],
                ],
                "symbol": [
                    "AAPL",
                    "AAPL",
                    "AAPL",
                    "MSFT",
                    "MSFT",
                    "MSFT",
                ],
                "return": [
                    None,
                    0.01,
                    0.02,
                    None,
                    -0.01,
                    0.03,
                ],
            }
        )
    )


def test_clean_initial_return_gaps_returns_return_data():
    result = clean_initial_return_gaps(
        _build_return_data()
    )

    assert isinstance(
        result,
        ReturnData,
    )


def test_clean_initial_return_gaps_removes_first_missing_return_per_symbol():
    result = clean_initial_return_gaps(
        _build_return_data()
    )

    assert len(result.frame) == 4

    assert (
        result.frame["return"]
        .isna()
        .sum()
        == 0
    )


def test_clean_initial_return_gaps_preserves_symbols():
    result = clean_initial_return_gaps(
        _build_return_data()
    )

    assert set(
        result.frame["symbol"]
    ) == {
        "AAPL",
        "MSFT",
    }


def test_clean_initial_return_gaps_preserves_valid_returns():
    result = clean_initial_return_gaps(
        _build_return_data()
    )

    aapl = (
        result.frame.loc[
            result.frame["symbol"] == "AAPL",
            "return",
        ]
        .tolist()
    )

    msft = (
        result.frame.loc[
            result.frame["symbol"] == "MSFT",
            "return",
        ]
        .tolist()
    )

    assert aapl == pytest.approx(
        [
            0.01,
            0.02,
        ]
    )

    assert msft == pytest.approx(
        [
            -0.01,
            0.03,
        ]
    )


def test_clean_initial_return_gaps_rejects_missing_return_after_first_observation():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": timestamps,
                "symbol": [
                    "AAPL",
                    "AAPL",
                    "AAPL",
                ],
                "return": [
                    None,
                    0.01,
                    None,
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="unexpected missing",
    ):
        clean_initial_return_gaps(
            return_data
        )


def test_clean_initial_return_gaps_rejects_missing_first_return_not_present():
    timestamps = pd.date_range(
        "2024-01-01",
        periods=3,
        freq="B",
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": timestamps,
                "symbol": [
                    "AAPL",
                    "AAPL",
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
        match="initial return",
    ):
        clean_initial_return_gaps(
            return_data
        )