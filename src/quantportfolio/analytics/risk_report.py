import pandas as pd

from quantportfolio.analytics.models import (
    RiskDecompositionReport,
)
from quantportfolio.analytics.risk_decomposition import (
    calculate_risk_decomposition,
)
from quantportfolio.portfolio.models import (
    PortfolioWeights,
)


def calculate_risk_decomposition_report(
    portfolio_weights: PortfolioWeights,
    covariance: pd.DataFrame,
) -> RiskDecompositionReport:
    """
    Calculate a reporting-friendly asset-level risk decomposition.

    The report combines portfolio weights with marginal,
    component, and percentage risk contributions in one table.
    """

    decomposition = calculate_risk_decomposition(
        portfolio_weights,
        covariance,
    )

    symbols = portfolio_weights.weights.index

    table = pd.DataFrame(
        {
            "weight": (
                portfolio_weights.weights
                .astype(float)
            ),
            "marginal_risk_contribution": (
                decomposition
                .marginal_contributions
            ),
            "component_risk_contribution": (
                decomposition
                .component_contributions
            ),
            "percentage_risk_contribution": (
                decomposition
                .percentage_contributions
            ),
        },
        index=symbols,
    )

    table.index.name = "symbol"

    return RiskDecompositionReport(
        portfolio_volatility=(
            decomposition.portfolio_volatility
        ),
        table=table,
    )