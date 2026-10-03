import httpx2

from unittest.mock import (
    Mock,
    patch,
)

from quantportfolio.data.universe import (
    load_nse_equity_universe,
)


def test_load_nse_equity_universe_downloads_and_parses_csv():
    response = Mock()

    response.text = (
        "SYMBOL,NAME OF COMPANY,SERIES\n"
        "INFY,Infosys Limited,EQ\n"
        "TCS,Tata Consultancy Services Limited,EQ\n"
    )

    response.raise_for_status.return_value = None

    with patch(
        "quantportfolio.data.universe.loader.httpx2.get",
        return_value=response,
    ):
        result = load_nse_equity_universe()

    assert [
        security.yahoo_symbol
        for security in result
    ] == [
        "INFY.NS",
        "TCS.NS",
    ]

def test_load_nse_equity_universe_uses_primary_source_when_active_source_times_out():
    primary_response = Mock()

    primary_response.text = (
        "SYMBOL,NAME OF COMPANY,SERIES\n"
        "INFY,Infosys Limited,EQ\n"
        "TCS,Tata Consultancy Services Limited,EQ\n"
    )

    primary_response.raise_for_status.return_value = None

    with patch(
        "quantportfolio.data.universe.loader.httpx2.get",
        side_effect=[
            primary_response,
            httpx2.ReadTimeout(
                "Active securities request timed out."
            ),
        ],
    ):
        result = load_nse_equity_universe()

    assert [
        security.yahoo_symbol
        for security in result
    ] == [
        "INFY.NS",
        "TCS.NS",
    ]