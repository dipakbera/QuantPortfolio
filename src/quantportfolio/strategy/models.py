from dataclasses import dataclass

@dataclass(frozen=True)
class StrategyConfig:
    """
    Configuration shared by portfolio optimization strategies.

    Parameters
    ----------
    min_weight:
        Minimum permitted weight for each asset.

    max_weight:
        Maximum permitted weight for each asset.

    risk_free_rate:
        Annual risk-free rate used by the Maximum Sharpe strategy.

    observations_per_year:
        Number of return observations per year used to convert
        annual rates to periodic rates.
    """

    min_weight: float = 0.0
    max_weight: float = 1.0
    risk_free_rate: float = 0.0
    observations_per_year: float = 252