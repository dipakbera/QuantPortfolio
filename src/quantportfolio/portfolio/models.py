from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class PortfolioWeights:
    """
    Portfolio asset weights indexed by symbol.

    The weights represent the capital allocation to each asset.
    """
    weights: pd.Series