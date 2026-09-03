import pandas as pd

from quantportfolio.returns.models import (
    ReturnData,
)


def clean_initial_return_gaps(
    return_data: ReturnData,
) -> ReturnData:
    """
    Remove the expected initial undefined return for each symbol.

    Close-to-close return calculation produces one undefined return
    for the first price observation of each symbol.

    Only that initial missing observation is removed. Missing returns
    occurring later in a symbol's history are rejected.
    """

    if not isinstance(
        return_data,
        ReturnData,
    ):
        raise ValueError(
            "Return data must be a ReturnData instance."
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

    frame = (
        frame
        .sort_values(
            [
                "symbol",
                "timestamp",
            ]
        )
        .reset_index(drop=True)
    )

    cleaned_frames = []

    for symbol, symbol_frame in frame.groupby(
        "symbol",
        sort=False,
    ):
        symbol_frame = (
            symbol_frame.copy()
        )

        first_return = (
            symbol_frame.iloc[0]["return"]
        )

        if not pd.isna(
            first_return
        ):
            raise ValueError(
                "Expected the initial return "
                f"for symbol '{symbol}' to be missing."
            )

        remaining = (
            symbol_frame.iloc[1:].copy()
        )

        if remaining.empty:
            raise ValueError(
                "Each symbol must contain at least "
                "two price observations."
            )

        if remaining["return"].isna().any():
            raise ValueError(
                "Return data contains unexpected missing "
                f"returns for symbol '{symbol}'."
            )

        cleaned_frames.append(
            remaining
        )

    cleaned = pd.concat(
        cleaned_frames,
        ignore_index=True,
    )

    return ReturnData(
        frame=cleaned
    )