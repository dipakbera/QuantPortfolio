from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ReturnData:
    """
    Canonical return representation for QuantPortfolio.

    The underlying DataFrame contains timestamp, symbol,
    and calculated return observations.
    """

    frame: pd.DataFrame