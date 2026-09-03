import pandas as pd

from quantportfolio.returns.models import (
    ReturnData,
)
from quantportfolio.strategy.validation import (
    validate_estimation_data,
)


def build_complete_return_matrix(
    estimation_data: ReturnData,
) -> pd.DataFrame:
    """
    Build a complete timestamp-by-symbol return matrix.

    The supplied ReturnData is validated first.

    Rows are sorted by timestamp and columns are ordered
    deterministically by symbol.

    Missing matrix cells are rejected because covariance-based
    strategies require a complete return matrix.
    """

    validate_estimation_data(
        estimation_data
    )

    return_matrix = (
        estimation_data.frame
        .pivot(
            index="timestamp",
            columns="symbol",
            values="return",
        )
        .sort_index()
        .sort_index(axis=1)
    )

    if return_matrix.isna().any().any():
        raise ValueError(
            "Return matrix contains missing values."
        )

    return return_matrix.astype(float)