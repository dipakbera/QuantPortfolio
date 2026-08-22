import numpy as np
import pandas as pd
import pytest

from quantportfolio.optimization._utilities import (
    build_feasible_initial_weights,
    validate_covariance_matrix,
)
from quantportfolio.optimization.models import PortfolioConstraints
from quantportfolio.optimization.scipy import (
    build_scipy_portfolio_constraints,
)


def test_validate_covariance_matrix_aligns_columns_to_row_symbols():
    covariance_matrix = pd.DataFrame(
        [
            [0.01, 0.04],
            [0.09, 0.01],
        ],
        index=["AAPL", "MSFT"],
        columns=["MSFT", "AAPL"],
        dtype=float,
    )

    aligned_covariance = validate_covariance_matrix(
        covariance_matrix,
    )

    expected_covariance = pd.DataFrame(
        [
            [0.04, 0.01],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    pd.testing.assert_frame_equal(
        aligned_covariance,
        expected_covariance,
    )


def test_validate_covariance_matrix_rejects_non_symmetric_matrix():
    covariance_matrix = pd.DataFrame(
        [
            [0.04, 0.02],
            [0.01, 0.09],
        ],
        index=["AAPL", "MSFT"],
        columns=["AAPL", "MSFT"],
        dtype=float,
    )

    with pytest.raises(ValueError, match="must be symmetric"):
        validate_covariance_matrix(covariance_matrix)


def test_build_feasible_initial_weights_respects_all_bounds():
    symbols = pd.Index(["AAPL", "MSFT"])
    constraints = PortfolioConstraints(
        lower_bounds=pd.Series(
            [0.20, 0.10],
            index=symbols,
            dtype=float,
        ),
        upper_bounds=pd.Series(
            [0.70, 0.80],
            index=symbols,
            dtype=float,
        ),
    )
    scipy_constraints = build_scipy_portfolio_constraints(
        symbols,
        constraints,
    )

    weights = build_feasible_initial_weights(
        scipy_constraints,
    )

    np.testing.assert_allclose(weights, [0.70, 0.30])