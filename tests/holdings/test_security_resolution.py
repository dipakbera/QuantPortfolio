from quantportfolio.data.universe import (
    NseSecurity,
)
from quantportfolio.holdings import (
    SecurityResolutionStatus,
    resolve_security_name,
)


def _build_universe():
    return [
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
        NseSecurity(
            symbol="IRFC",
            name=(
                "Indian Railway Finance "
                "Corporation Limited"
            ),
            series="EQ",
        ),
    ]


def test_security_resolution_exact_match_is_resolved():
    universe = _build_universe()

    result = resolve_security_name(
        "ITC Limited",
        universe,
    )

    assert (
        result.status
        is SecurityResolutionStatus.RESOLVED
    )
    assert result.resolved_symbol == "ITC.NS"
    assert result.score == 1.0


def test_security_resolution_requires_review_for_fuzzy_match():
    universe = _build_universe()

    result = resolve_security_name(
        "TATA POWER COMPANY LTD",
        universe,
        review_threshold=0.70,
    )

    assert (
        result.status
        is SecurityResolutionStatus.REVIEW
    )

    assert result.resolved_symbol is None
    assert (
        result.candidate_symbol
        == "TATAPOWER.NS"
    )

def test_security_resolution_uses_confirmed_alias():
    universe = [
        NseSecurity(
            symbol="IRFC",
            name=(
                "Indian Railway Finance "
                "Corporation Limited"
            ),
            series="EQ",
        ),
    ]

    result = resolve_security_name(
        "INDIAN RAILWAY FIN CORP L",
        universe,
    )

    assert (
        result.status
        is SecurityResolutionStatus.RESOLVED
    )
    assert result.resolved_symbol == "IRFC.NS"
    assert result.score == 1.0

def test_security_resolution_does_not_accept_alias_missing_from_universe():
    universe = [
        NseSecurity(
            symbol="ITC",
            name="ITC Limited",
            series="EQ",
        ),
    ]

    result = resolve_security_name(
        "BROKER OLD NAME",
        universe,
        aliases={
            "BROKER OLD NAME": "OLDSYMBOL",
        },
        review_threshold=0.99,
    )

    assert (
        result.status
        is SecurityResolutionStatus.UNRESOLVED
    )
    assert result.resolved_symbol is None

