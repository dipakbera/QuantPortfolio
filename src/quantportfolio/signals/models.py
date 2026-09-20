from dataclasses import dataclass
from enum import Enum


class SignalDirection(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class SignalResult:
    direction: SignalDirection
    value: float | None
    reason: str