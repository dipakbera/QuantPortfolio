import pandas as pd

from quantportfolio.portfolio.models import PortfolioWeights


class EqualWeightStrategy:
    """
    Equal-weight portfolio strategy.

    Each asset with at least one valid return observation
    receives an equal portfolio weight.
    """

    def __call__(
        self,
        estimation_data,
        window,
    ) -> PortfolioWeights:
        """
        Construct an equal-weight portfolio from estimation data.
        """

        frame = estimation_data.frame.copy()

        if frame.empty:
            raise ValueError(
                "Estimation data cannot be empty."
            )

        required_columns = {
            "timestamp",
            "symbol",
            "return",
        }

        missing_columns = required_columns.difference(
            frame.columns
        )

        if missing_columns:
            raise ValueError(
                "Estimation data is missing required columns."
            )

        # The first observation for a symbol can legitimately
        # have a missing return because there is no previous
        # price. Ignore those observations.
        valid_returns = frame.loc[
            frame["return"].notna()
        ]

        # No asset has a usable return observation.
        if valid_returns.empty:
            raise ValueError(
                "Estimation data contains no assets with valid returns."
            )

        # Use unique symbols and deterministic alphabetical ordering.
        symbols = sorted(
            valid_returns["symbol"]
            .drop_duplicates()
            .tolist()
        )

        if not symbols:
            raise ValueError(
                "Estimation data contains no assets with valid returns."
            )

        weight = 1.0 / len(symbols)

        # IMPORTANT:
        # Do not assign an index name. The test contract expects
        # an ordinary unnamed Index.
        weights = pd.Series(
            weight,
            index=pd.Index(symbols),
            dtype=float,
        )

        return PortfolioWeights(
            weights=weights,
        )