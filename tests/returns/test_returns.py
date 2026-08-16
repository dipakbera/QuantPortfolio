import pandas as pd
import pytest

from quantportfolio.data.models import MarketData
from quantportfolio.returns.models import ReturnData
from quantportfolio.returns.simple import calculate_simple_returns

def test_simple_returns():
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
            "symbol": ["AAPL", "AAPL", "AAPL"],
            "close": [100.0, 105.0, 102.0],
        }
    )

    market_data = MarketData(frame=data)

    result = calculate_simple_returns(market_data)

    assert isinstance(result, ReturnData)
    assert pd.isna(result.frame.loc[0, "return"])
    assert result.frame.loc[1, "return"] == pytest.approx(0.05)
    assert result.frame.loc[2, "return"] == pytest.approx(
        (102.0 / 105.0) - 1
    )


def test_simple_returns_are_calculated_independently_per_symbol():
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
            "close": [
                100.0,
                105.0,
                200.0,
                220.0,
            ],
        }
    )

    market_data = MarketData(frame=data)

    result = calculate_simple_returns(market_data)

    assert pd.isna(result.frame.loc[0, "return"])
    assert result.frame.loc[1, "return"] == pytest.approx(0.05)

    assert pd.isna(result.frame.loc[2, "return"])
    assert result.frame.loc[3, "return"] == pytest.approx(0.10)


def test_simple_returns_accepts_market_data_and_returns_return_data():
    from quantportfolio.data.models import MarketData
    from quantportfolio.returns.models import ReturnData

    market_data = MarketData(
        frame=pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2026-01-05",
                        "2026-01-06",
                    ],
                    utc=True,
                ),
                "symbol": ["AAPL", "AAPL"],
                "open": [100.0, 105.0],
                "high": [101.0, 106.0],
                "low": [99.0, 104.0],
                "close": [100.0, 105.0],
                "volume": [1_000_000, 1_100_000],
            }
        )
    )

    result = calculate_simple_returns(market_data)

    assert isinstance(result, ReturnData)
    assert pd.isna(result.frame.loc[0, "return"])
    assert result.frame.loc[1, "return"] == pytest.approx(0.05)

def test_simple_returns_do_not_modify_input():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-05",
                    "2026-01-06",
                ],
                utc=True,
            ),
            "symbol": ["AAPL", "AAPL"],
            "close": [100.0, 105.0],
        }
    )

    market_data = MarketData(frame=data)

    original_columns = market_data.frame.columns.tolist()
    original_frame = market_data.frame.copy(deep=True)

    calculate_simple_returns(market_data)

    pd.testing.assert_frame_equal(
        market_data.frame,
        original_frame,
    )

    assert market_data.frame.columns.tolist() == original_columns

def test_simple_returns_reject_unsorted_market_data():
    data = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-01-06",
                    "2026-01-05",
                ],
                utc=True,
            ),
            "symbol": ["AAPL", "AAPL"],
            "close": [105.0, 100.0],
        }
    )

    market_data = MarketData(frame=data)

    with pytest.raises(
        ValueError,
        match="chronologically ordered",
    ):
        calculate_simple_returns(market_data)