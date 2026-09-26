import pandas as pd
import pytest

from quantportfolio.holdings import (
    parse_holdings_frame,
)


def test_parse_holdings_frame_reads_broker_statement():
    frame = pd.DataFrame(
        {
            "Stock Name": [
                "ITC LTD",
                "TATA POWER CO LTD",
            ],
            "Quantity": [
                22,
                91,
            ],
            "Average buy price": [
                309.41,
                303.81,
            ],
            "Buy value": [
                6807.02,
                27646.71,
            ],
        }
    )

    holdings = parse_holdings_frame(
        frame
    )

    assert len(holdings) == 2

    assert holdings[0].stock_name == (
        "ITC LTD"
    )
    assert holdings[0].quantity == 22.0
    assert (
        holdings[0]
        .average_buy_price
        == pytest.approx(309.41)
    )

    assert holdings[1].stock_name == (
        "TATA POWER CO LTD"
    )


def test_parse_holdings_frame_requires_expected_columns():
    frame = pd.DataFrame(
        {
            "Stock Name": [
                "ITC LTD"
            ],
            "Quantity": [
                22
            ],
        }
    )

    with pytest.raises(
        ValueError,
        match=(
            "Holdings statement is missing "
            "required column"
        ),
    ):
        parse_holdings_frame(
            frame
        )