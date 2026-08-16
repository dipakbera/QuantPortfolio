import pandas as pd

from quantportfolio.returns.models import ReturnData


def calculate_volatility(
    return_data: ReturnData,
) -> pd.Series:
    """
    Calculate sample return volatility for each symbol.

    Missing return observations are ignored.
    """
    return return_data.frame.groupby("symbol")["return"].std()

