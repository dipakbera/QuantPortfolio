from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class PortfolioConstraints:
    """
    Investment-mandate constraints for a portfolio.

    Fully invested and long-only are always required.
    Symbol-indexed lower and upper bounds are optional.
    """
    lower_bounds: pd.Series | None = None
    upper_bounds: pd.Series | None = None