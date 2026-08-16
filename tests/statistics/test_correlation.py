import pandas as pd
import pytest

from quantportfolio.returns.models import ReturnData
from quantportfolio.statistics.correlation import calculate_correlation


def test_calculate_correlation():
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

    return_data = ReturnData(frame=data)

    result = calculate_correlation(return_data)

    assert result.loc["AAPL", "AAPL"] == pytest.approx(1.0)


def test_calculate_correlation_between_symbols():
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

    result = calculate_correlation(return_data)

    assert result.loc["AAPL", "MSFT"] == pytest.approx(1.0)
    assert result.loc["MSFT", "AAPL"] == pytest.approx(1.0)


def test_calculate_negative_correlation():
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
                -0.01,
                -0.03,
                -0.02,
            ],
        }
    )

    combined = pd.concat(
        [data, data_msft],
        ignore_index=True,
    )

    return_data = ReturnData(frame=combined)

    result = calculate_correlation(return_data)

    assert result.loc["AAPL", "MSFT"] == pytest.approx(-1.0)
    assert result.loc["MSFT", "AAPL"] == pytest.approx(-1.0)


def test_calculate_correlation_is_nan_for_constant_returns():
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
                0.02,
                0.02,
                0.02,
            ],
        }
    )

    return_data = ReturnData(frame=data)

    result = calculate_correlation(return_data)

    assert pd.isna(result.loc["AAPL", "AAPL"])