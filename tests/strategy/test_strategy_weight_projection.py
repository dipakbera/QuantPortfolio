import pandas as pd
import pytest

from quantportfolio.optimization.models import (
    PortfolioConstraints,
)
from quantportfolio.strategy.weights import (
    project_weights_to_constraints,
)

def test_projection_respects_upper_bound():
    target = pd.Series(
        [0.90, 0.10],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.0, 0.0],
            index=target.index,
        ),
        upper_bounds=pd.Series(
            [0.60, 1.0],
            index=target.index,
        ),
    )

    result = project_weights_to_constraints(
        target,
        constraints,
    )

    assert result.weights["AAPL"] <= 0.60 + 1e-8
    assert result.weights.sum() == pytest.approx(1.0)

def test_projection_respects_lower_bound():
    target = pd.Series(
        [0.95, 0.05],
        index=["AAPL", "MSFT"],
        dtype=float,
    )

    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.0, 0.20],
            index=target.index,
        ),
        upper_bounds=pd.Series(
            [1.0, 1.0],
            index=target.index,
        ),
    )

    result = project_weights_to_constraints(
        target,
        constraints,
    )

    assert result.weights["MSFT"] >= 0.20 - 1e-8
    assert result.weights.sum() == pytest.approx(1.0)