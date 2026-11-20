from dataclasses import dataclass

import pandas as pd

from quantportfolio.data.universe.nse import (
    NseSecurity,
)
from quantportfolio.holdings.models import (
    ImportedHolding,
)
from quantportfolio.holdings.resolution import (
    SecurityResolution,
    resolve_security_name,
)


@dataclass(frozen=True)
class HoldingResolutionRecord:
    holding: ImportedHolding
    resolution: SecurityResolution


def resolve_imported_holdings(
    holdings: list[ImportedHolding],
    universe: list[NseSecurity],
    *,
    review_threshold: float = 0.80,
    aliases: dict[str, str] | None = None,
) -> list[HoldingResolutionRecord]:
    return [
        HoldingResolutionRecord(
            holding=holding,
            resolution=resolve_security_name(
                holding.stock_name,
                universe,
                review_threshold=review_threshold,
                aliases=aliases,
            ),
        )
        for holding in holdings
    ]


def build_holding_resolution_frame(
    records: list[HoldingResolutionRecord],
) -> pd.DataFrame:
    rows = []

    for record in records:
        holding = record.holding
        resolution = record.resolution

        rows.append(
            {
                "broker_name": holding.stock_name,
                "quantity": holding.quantity,
                "average_buy_price": (
                    holding.average_buy_price
                ),
                "buy_value": holding.buy_value,
                "status": resolution.status.value,
                "resolved_symbol": (
                    resolution.resolved_symbol
                ),
                "candidate_symbol": (
                    resolution.candidate_symbol
                ),
                "matched_nse_name": (
                    resolution.matched_name
                ),
                "match_score": (
                    resolution.score
                ),
            }
        )

    return pd.DataFrame(rows)