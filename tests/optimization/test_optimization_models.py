import pandas as pd

from quantportfolio.optimization.models import OptimizationResult
from quantportfolio.portfolio.models import PortfolioWeights


def test_optimization_result_stores_solver_output_and_weights():
    portfolio_weights = PortfolioWeights(
        weights=pd.Series(
            [0.60, 0.40],
            index=["AAPL", "MSFT"],
            dtype=float,
        )
    )

    result = OptimizationResult(
        portfolio_weights=portfolio_weights,
        objective_value=0.025,
        success=True,
        status=0,
        message="Optimization terminated successfully",
        iterations=5,
    )

    assert result.portfolio_weights == portfolio_weights
    assert result.objective_value == 0.025
    assert result.success is True
    assert result.status == 0
    assert result.message == "Optimization terminated successfully"
    assert result.iterations == 5