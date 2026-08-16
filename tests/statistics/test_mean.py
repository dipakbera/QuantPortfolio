import pandas as pd
import pytest

from quantportfolio.returns.models import ReturnData
from quantportfolio.statistics.mean import calculate_mean_returns


def test_calculate_mean_returns():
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
            "symbol": ["AAPL", "AAPL", "AAPL", "AAPL"],
            "return": [float("nan"), 0.05, -0.02, 0.03],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_mean_returns(return_data)

    assert result["AAPL"] == pytest.approx(0.02)

def test_calculate_mean_returns_independently_per_symbol():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-05",
                    "2026-01-06",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "MSFT",
                "MSFT",
            ],
            "return": [
                float("nan"),
                0.05,
                float("nan"),
                0.10,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_mean_returns(return_data)

    assert result["AAPL"] == pytest.approx(0.05)
    assert result["MSFT"] == pytest.approx(0.10)

def test_calculate_mean_returns_preserves_missing_mean():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                    "2026-01-05",
                    "2026-01-06",
                ],
                utc=True,
            ),
            "symbol": [
                "AAPL",
                "AAPL",
                "MSFT",
                "MSFT",
            ],
            "return": [
                float("nan"),
                0.05,
                float("nan"),
                float("nan"),
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_mean_returns(return_data)

    assert result["AAPL"] == pytest.approx(0.05)
    assert pd.isna(result["MSFT"])