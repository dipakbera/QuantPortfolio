import pandas as pd
import pytest

from quantportfolio.returns.models import ReturnData
from quantportfolio.statistics.volatility import calculate_volatility


def test_calculate_volatility():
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
            "return": [
                float("nan"),
                0.05,
                -0.02,
                0.03,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_volatility(return_data)

    expected = pd.Series(
        [0.0360555],
        index=pd.Index(["AAPL"], name="symbol"),
        name="return",
    )

    pd.testing.assert_series_equal(
        result,
        expected,
        rtol=1e-5,
        atol=1e-7,
    )

def test_calculate_volatility_independently_per_symbol():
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
                -0.02,
                float("nan"),
                0.10,
                -0.04,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_volatility(return_data)

    assert result["AAPL"] == pytest.approx(
        0.04949747,
        rel=1e-5,
    )

    assert result["MSFT"] == pytest.approx(
        0.09899495,
        rel=1e-5,
    )

def test_calculate_volatility_preserves_missing_volatility():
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

    result = calculate_volatility(return_data)

    assert pd.isna(result["AAPL"])
    assert pd.isna(result["MSFT"])