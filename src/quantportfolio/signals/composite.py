from dataclasses import dataclass
from enum import Enum

from quantportfolio.signals.models import (
    SignalDirection,
    SignalResult,
)


class InvestmentIndication(str, Enum):
    ACCUMULATE = "accumulate"
    HOLD = "hold"
    REDUCE = "reduce"
    NO_SIGNAL = "no_signal"


@dataclass(frozen=True)
class CompositeSignalResult:
    indication: InvestmentIndication
    score: int
    available_signals: int
    reason: str


def composite_signal(
    *,
    trend: SignalResult,
    momentum: SignalResult,
    volatility: SignalResult,
    relative_strength: SignalResult,
) -> CompositeSignalResult:
    signals = (
        trend,
        momentum,
        volatility,
        relative_strength,
    )

    usable_signals = [
        signal
        for signal in signals
        if signal.direction is not SignalDirection.UNAVAILABLE
    ]

    available_signals = len(usable_signals)

    if available_signals < 3:
        return CompositeSignalResult(
            indication=InvestmentIndication.NO_SIGNAL,
            score=0,
            available_signals=available_signals,
            reason=(
                "At least three usable signals are required "
                "to produce an investment indication."
            ),
        )

    direction_scores = {
        SignalDirection.POSITIVE: 1,
        SignalDirection.NEUTRAL: 0,
        SignalDirection.NEGATIVE: -1,
    }

    score = sum(
        direction_scores[signal.direction]
        for signal in usable_signals
    )

    if score >= 2:
        indication = InvestmentIndication.ACCUMULATE
        reason = (
            "The available signals are predominantly positive."
        )

    elif score <= -2:
        indication = InvestmentIndication.REDUCE
        reason = (
            "The available signals are predominantly negative."
        )

    else:
        indication = InvestmentIndication.HOLD
        reason = (
            "The available signals do not show a strong "
            "positive or negative consensus."
        )

    return CompositeSignalResult(
        indication=indication,
        score=score,
        available_signals=available_signals,
        reason=reason,
    )