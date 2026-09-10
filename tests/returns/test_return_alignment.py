import pandas as pd
import pytest

from quantportfolio.returns.alignment import (
    align_return_data_to_common_calendar,
)
from quantportfolio.returns.models import (
    ReturnData,
)


def _build_misaligned_return_data() -> ReturnData:
    timestamps = pd.date_range(
        "2024-01-01",
        periods=4,
        freq="B",
    )

    return ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamps[0],
                    timestamps[1],
                    timestamps[2],
                    timestamps[1],
                    timestamps[2],
                    timestamps[3],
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
                    0.01,
                    0.02,
                    0.03,
                    -0.01,
                    0.01,
                    0.02,
                ],
            }
        )
    )


def test_align_return_data_to_common_calendar_returns_return_data():
    result = align_return_data_to_common_calendar(
        _build_misaligned_return_data()
    )

    assert isinstance(
        result,
        ReturnData,
    )


def test_align_return_data_to_common_calendar_keeps_only_common_timestamps():
    result = align_return_data_to_common_calendar(
        _build_misaligned_return_data()
    )

    timestamps = (
        result.frame["timestamp"]
        .drop_duplicates()
        .tolist()
    )

    expected = pd.date_range(
        "2024-01-02",
        periods=2,
        freq="B",
    ).tolist()

    assert timestamps == expected


def test_align_return_data_to_common_calendar_preserves_all_symbols():
    result = align_return_data_to_common_calendar(
        _build_misaligned_return_data()
    )

    assert set(
        result.frame["symbol"]
    ) == {
        "AAPL",
        "MSFT",
    }


def test_align_return_data_to_common_calendar_produces_complete_matrix():
    result = align_return_data_to_common_calendar(
        _build_misaligned_return_data()
    )

    counts = (
        result.frame.groupby("timestamp")["symbol"]
        .nunique()
    )

    assert (
        counts == 2
    ).all()


def test_align_return_data_to_common_calendar_rejects_duplicate_observations():
    timestamp = pd.Timestamp(
        "2024-01-01"
    )

    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": [
                    timestamp,
                    timestamp,
                ],
                "symbol": [
                    "AAPL",
                    "AAPL",
                ],
                "return": [
                    0.01,
                    0.02,
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="Duplicate",
    ):
        align_return_data_to_common_calendar(
            return_data
        )


def test_align_return_data_to_common_calendar_rejects_missing_returns():
    return_data = ReturnData(
        frame=pd.DataFrame(
            {
                "timestamp": pd.date_range(
                    "2024-01-01",
                    periods=2,
                    freq="B",
                ),
                "symbol": [
                    "AAPL",
                    "AAPL",
                ],
                "return": [
                    0.01,
                    None,
                ],
            }
        )
    )

    with pytest.raises(
        ValueError,
        match="missing",
    ):
        align_return_data_to_common_calendar(
            return_data
        )


def test_align_return_data_to_common_calendar_rejects_insufficient_common_history():
    return_data = _build_misaligned_return_data()

    with pytest.raises(
        ValueError,
        match="common observations",
    ):
        align_return_data_to_common_calendar(
            return_data,
            minimum_observations=3,
        )


def test_align_return_data_to_common_calendar_respects_minimum_observations():
    result = align_return_data_to_common_calendar(
        _build_misaligned_return_data(),
        minimum_observations=2,
    )

    assert (
        result.frame["timestamp"]
        .nunique()
        == 2
    )