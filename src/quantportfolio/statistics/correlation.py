import pandas as pd

from quantportfolio.returns.models import ReturnData


def calculate_correlation(
    return_data: ReturnData,
) -> pd.DataFrame:
    """
    Calculate the correlation matrix of returns.

    Missing return observations are handled pairwise by pandas.
    """
    return return_data.frame.pivot(
        index="timestamp",
        columns="symbol",
        values="return",
    ).corr()


