from quantportfolio.signals import (
    InvestmentIndication,
    SignalDirection,
    SignalResult,
    composite_signal,
)


def _signal(
    direction: SignalDirection,
) -> SignalResult:
    return SignalResult(
        direction=direction,
        value=None,
        reason="test signal",
    )


def test_composite_signal_produces_accumulate_and_reduce_indications():
    accumulate = composite_signal(
        trend=_signal(SignalDirection.POSITIVE),
        momentum=_signal(SignalDirection.POSITIVE),
        volatility=_signal(SignalDirection.NEUTRAL),
        relative_strength=_signal(SignalDirection.POSITIVE),
    )

    reduce = composite_signal(
        trend=_signal(SignalDirection.NEGATIVE),
        momentum=_signal(SignalDirection.NEGATIVE),
        volatility=_signal(SignalDirection.NEUTRAL),
        relative_strength=_signal(SignalDirection.NEGATIVE),
    )

    assert (
        accumulate.indication
        is InvestmentIndication.ACCUMULATE
    )
    assert accumulate.score == 3

    assert (
        reduce.indication
        is InvestmentIndication.REDUCE
    )
    assert reduce.score == -3


def test_composite_signal_requires_three_usable_signals():
    result = composite_signal(
        trend=_signal(SignalDirection.POSITIVE),
        momentum=_signal(SignalDirection.UNAVAILABLE),
        volatility=_signal(SignalDirection.UNAVAILABLE),
        relative_strength=_signal(SignalDirection.NEGATIVE),
    )

    assert (
        result.indication
        is InvestmentIndication.NO_SIGNAL
    )
    assert result.available_signals == 2