import pandas as pd

from quantportfolio.returns.models import ReturnData


def calculate_mean_returns(
    return_data: ReturnData,
) -> pd.Series:
    """
    Calculate the arithmetic mean return for each symbol.

    Missing return observations are ignored.
    """
    return return_data.frame.groupby("symbol")["return"].mean()