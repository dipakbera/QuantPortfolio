import pandas as pd
import pytest

from quantportfolio.returns.models import ReturnData
from quantportfolio.statistics.covariance import calculate_covariance


def test_calculate_covariance():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                    "2026-01-08",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "AAPL",
                "AAPL",
            ],
            "return": [
                float("nan"),
                0.05,
                -0.02,
                0.03,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_covariance(return_data)

    assert result.loc["AAPL", "AAPL"] == pytest.approx(
        0.0013
    )

def test_calculate_covariance_between_symbols():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "AAPL",
            ],
            "return": [
                0.01,
                0.03,
                0.02,
            ],
        }
    )

    data_msft = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                ],
                utc=True,
            ),
            "symbol": [
                "MSFT",
                "MSFT",
                "MSFT",
            ],
            "return": [
                0.02,
                0.04,
                0.03,
            ],
        }
    )

    combined = pd.concat(
        [data, data_msft],
        ignore_index=True,
    )

    return_data = ReturnData(frame=combined)

    result = calculate_covariance(return_data)

    assert result.loc["AAPL", "MSFT"] == pytest.approx(
        0.0001
    )

    assert result.loc["MSFT", "AAPL"] == pytest.approx(
        0.0001
    )

def test_calculate_covariance_uses_pairwise_valid_observations():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "AAPL",
                "MSFT",
                "MSFT",
                "MSFT",
            ],
            "return": [
                float("nan"),
                0.05,
                0.03,
                float("nan"),
                0.02,
                0.01,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_covariance(return_data)

    assert result.loc["AAPL", "MSFT"] == pytest.approx(
        0.0001
    )

def test_covariance_matrix_is_symmetric_and_diagonal_is_variance():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-07",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "AAPL",
                "MSFT",
                "MSFT",
                "MSFT",
            ],
            "return": [
                0.01,
                0.03,
                0.02,
                0.02,
                0.04,
                0.03,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_covariance(return_data)

    # Covariance must be symmetric.
    assert result.loc["AAPL", "MSFT"] == pytest.approx(
        result.loc["MSFT", "AAPL"]
    )

    # Diagonal elements are variances.
    assert result.loc["AAPL", "AAPL"] == pytest.approx(
        0.0001
    )

    assert result.loc["MSFT", "MSFT"] == pytest.approx(
        0.0001
    )