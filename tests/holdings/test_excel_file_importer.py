import pandas as pd

from quantportfolio.holdings import (
    load_holdings_excel,
)


def test_load_holdings_excel_reads_statement(
    tmp_path,
):
    path = (
        tmp_path
        / "holdings.xlsx"
    )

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

    frame.to_excel(
        path,
        index=False,
    )

    holdings = load_holdings_excel(
        path
    )

    assert len(holdings) == 2
    assert (
        holdings[0].stock_name
        == "ITC LTD"
    )
    assert (
        holdings[1].stock_name
        == "TATA POWER CO LTD"
    )