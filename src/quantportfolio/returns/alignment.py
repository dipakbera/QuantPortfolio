from numbers import Integral

import pandas as pd

from quantportfolio.returns.models import (
    ReturnData,
)


def align_return_data_to_common_calendar(
    return_data: ReturnData,
    minimum_observations: int = 1,
) -> ReturnData:
    """
    Align multi-asset return data to the common observation calendar.

    Only timestamps present for every symbol are retained.

    Missing observations are never forward-filled or inferred.

    Args:
        return_data:
            Canonical return data.

        minimum_observations:
            Minimum number of common timestamps required after
            alignment.

    Returns:
        ReturnData containing only complete common-calendar
        observations.
    """

    if not isinstance(
        return_data,
        ReturnData,
    ):
        raise ValueError(
            "Return data must be a ReturnData instance."
        )

    if (
        not isinstance(
            minimum_observations,
            Integral,
        )
        or isinstance(
            minimum_observations,
            bool,
        )
        or minimum_observations <= 0
    ):
        raise ValueError(
            "Minimum observations must be a positive integer."
        )

    frame = return_data.frame.copy()

    required_columns = {
        "timestamp",
        "symbol",
        "return",
    }

    missing_columns = (
        required_columns
        - set(frame.columns)
    )

    if missing_columns:
        raise ValueError(
            "Return data is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    if frame.empty:
        raise ValueError(
            "Return data cannot be empty."
        )

    if frame[
        [
            "timestamp",
            "symbol",
        ]
    ].duplicated().any():
        raise ValueError(
            "Duplicate (timestamp, symbol) observations "
            "are not allowed."
        )

    if frame["timestamp"].isna().any():
        raise ValueError(
            "Return data contains missing timestamps."
        )

    if frame["symbol"].isna().any():
        raise ValueError(
            "Return data contains missing symbols."
        )

    if frame["return"].isna().any():
        raise ValueError(
            "Return data contains missing returns."
        )

    symbol_count = (
        frame["symbol"]
        .nunique()
    )

    if symbol_count == 0:
        raise ValueError(
            "Return data must contain at least one symbol."
        )

    timestamp_counts = (
        frame.groupby("timestamp")["symbol"]
        .nunique()
    )

    common_timestamps = (
        timestamp_counts.loc[
            timestamp_counts
            == symbol_count
        ]
        .index
    )

    if len(
        common_timestamps
    ) < minimum_observations:
        raise ValueError(
            "Return data does not contain enough "
            "common observations."
        )

    aligned = (
        frame.loc[
            frame["timestamp"].isin(
                common_timestamps
            )
        ]
        .sort_values(
            [
                "symbol",
                "timestamp",
            ]
        )
        .reset_index(drop=True)
    )

    return ReturnData(
        frame=aligned
    )