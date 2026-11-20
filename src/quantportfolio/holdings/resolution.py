from dataclasses import dataclass
from difflib import SequenceMatcher
from enum import Enum
import re

from quantportfolio.data.universe.nse import (
    NseSecurity,
)
from quantportfolio.holdings.aliases import (
    DEFAULT_SECURITY_ALIASES,
)


class SecurityResolutionStatus(str, Enum):
    RESOLVED = "resolved"
    REVIEW = "review"
    UNRESOLVED = "unresolved"


@dataclass(frozen=True)
class SecurityResolution:
    original_name: str
    status: SecurityResolutionStatus

    resolved_symbol: str | None
    candidate_symbol: str | None

    matched_name: str | None
    score: float


def resolve_security_name(
    stock_name: str,
    universe: list[NseSecurity],
    *,
    review_threshold: float = 0.80,
    aliases: dict[str, str] | None = None,
) -> SecurityResolution:
    if not isinstance(stock_name, str):
        raise TypeError(
            "stock_name must be a string."
        )

    original_name = stock_name.strip()

    if not original_name:
        raise ValueError(
            "stock_name cannot be empty."
        )

    if not universe:
        return SecurityResolution(
            original_name=original_name,
            status=(
                SecurityResolutionStatus.UNRESOLVED
            ),
            resolved_symbol=None,
            candidate_symbol=None,
            matched_name=None,
            score=0.0,
        )

    normalized_input = (
        _normalize_security_name(
            original_name
        )
    )

    # ---------------------------------------------------------
    # Confirmed broker-name aliases
    # ---------------------------------------------------------

    alias_registry = (
        DEFAULT_SECURITY_ALIASES
        if aliases is None
        else aliases
    )

    normalized_aliases = {
        _normalize_security_name(name): symbol
        for name, symbol
        in alias_registry.items()
    }

    alias_symbol = normalized_aliases.get(
        normalized_input
    )

    if alias_symbol is not None:
        matching_security = next(
            (
                security
                for security in universe
                if security.symbol.upper()
                == alias_symbol.upper()
            ),
            None,
        )

        if matching_security is not None:
            return SecurityResolution(
                original_name=original_name,
                status=(
                    SecurityResolutionStatus.RESOLVED
                ),
                resolved_symbol=(
                    matching_security.yahoo_symbol
                ),
                candidate_symbol=None,
                matched_name=(
                    matching_security.name
                ),
                score=1.0,
            )

    # ---------------------------------------------------------
    # Exact normalized match
    # ---------------------------------------------------------

    for security in universe:
        normalized_nse_name = (
            _normalize_security_name(
                security.name
            )
        )

        if (
            normalized_input
            == normalized_nse_name
        ):
            return SecurityResolution(
                original_name=original_name,
                status=(
                    SecurityResolutionStatus.RESOLVED
                ),
                resolved_symbol=(
                    security.yahoo_symbol
                ),
                candidate_symbol=None,
                matched_name=security.name,
                score=1.0,
            )

    # ---------------------------------------------------------
    # Fuzzy candidate search
    # ---------------------------------------------------------

    best_security = None
    best_score = 0.0

    for security in universe:
        normalized_nse_name = (
            _normalize_security_name(
                security.name
            )
        )

        score = SequenceMatcher(
            None,
            normalized_input,
            normalized_nse_name,
        ).ratio()

        if score > best_score:
            best_score = score
            best_security = security

    if (
        best_security is not None
        and best_score >= review_threshold
    ):
        return SecurityResolution(
            original_name=original_name,
            status=(
                SecurityResolutionStatus.REVIEW
            ),
            resolved_symbol=None,
            candidate_symbol=(
                best_security.yahoo_symbol
            ),
            matched_name=(
                best_security.name
            ),
            score=best_score,
        )

    return SecurityResolution(
        original_name=original_name,
        status=(
            SecurityResolutionStatus.UNRESOLVED
        ),
        resolved_symbol=None,
        candidate_symbol=None,
        matched_name=(
            best_security.name
            if best_security is not None
            else None
        ),
        score=best_score,
    )


def resolve_security_names(
    stock_names: list[str],
    universe: list[NseSecurity],
    *,
    review_threshold: float = 0.80,
    aliases: dict[str, str] | None = None,
) -> list[SecurityResolution]:
    return [
        resolve_security_name(
            stock_name,
            universe,
            review_threshold=review_threshold,
            aliases=aliases,
        )
        for stock_name in stock_names
    ]


def _normalize_security_name(
    value: str,
) -> str:
    normalized = value.upper()

    normalized = re.sub(
        r"[^A-Z0-9]+",
        " ",
        normalized,
    )

    normalized = re.sub(
        r"\s+",
        " ",
        normalized,
    )

    return normalized.strip()