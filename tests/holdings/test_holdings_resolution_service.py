from quantportfolio.data.universe import (
    NseSecurity,
)
from quantportfolio.holdings import (
    ImportedHolding,
    SecurityResolutionStatus,
    build_holding_resolution_frame,
    resolve_imported_holdings,
)


def test_resolve_imported_holdings_builds_reviewable_report():
    holdings = [
        ImportedHolding(
            stock_name="ITC Limited",
            quantity=22,
            average_buy_price=309.41,
            buy_value=6807.02,
        ),
        ImportedHolding(
            stock_name="TATA POWER COMPANY LTD",
            quantity=91,
            average_buy_price=303.81,
            buy_value=27646.71,
        ),
    ]

    universe = [
        NseSecurity(
            symbol="ITC",
            name="ITC Limited",
            series="EQ",
        ),
        NseSecurity(
            symbol="TATAPOWER",
            name="Tata Power Company Limited",
            series="EQ",
        ),
    ]

    records = resolve_imported_holdings(
        holdings,
        universe,
        review_threshold=0.70,
    )

    assert (
        records[0].resolution.status
        is SecurityResolutionStatus.RESOLVED
    )

    assert (
        records[1].resolution.status
        is SecurityResolutionStatus.REVIEW
    )

    frame = build_holding_resolution_frame(
        records
    )

    assert frame.loc[
        0,
        "resolved_symbol",
    ] == "ITC.NS"

    assert frame.loc[
        1,
        "candidate_symbol",
    ] == "TATAPOWER.NS"