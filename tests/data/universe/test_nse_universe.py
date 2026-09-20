import pandas as pd

from quantportfolio.data.universe import (
    build_nse_equity_universe,
)


def test_build_nse_equity_universe_keeps_eq_securities():
    frame = pd.DataFrame(
        {
            "SYMBOL": [
                "INFY",
                "RELIANCE",
                "SOMEPREF",
            ],
            "NAME OF COMPANY": [
                "Infosys Limited",
                "Reliance Industries Limited",
                "Some Preference Share",
            ],
            "SERIES": [
                "EQ",
                "EQ",
                "P1",
            ],
        }
    )

    result = build_nse_equity_universe(
        frame
    )

    assert [
        item.yahoo_symbol
        for item in result
    ] == [
        "INFY.NS",
        "RELIANCE.NS",
    ]


def test_build_nse_equity_universe_preserves_company_name():
    frame = pd.DataFrame(
        {
            "SYMBOL": ["TCS"],
            "NAME OF COMPANY": [
                "Tata Consultancy Services Limited"
            ],
            "SERIES": ["EQ"],
        }
    )

    result = build_nse_equity_universe(
        frame
    )

    assert len(result) == 1
    assert result[0].symbol == "TCS"
    assert (
        result[0].name
        == "Tata Consultancy Services Limited"
    )
    assert result[0].yahoo_symbol == "TCS.NS"