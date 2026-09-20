from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class NseSecurity:
    symbol: str
    name: str
    series: str

    @property
    def yahoo_symbol(self) -> str:
        return f"{self.symbol}.NS"


def build_nse_equity_universe(
    frame: pd.DataFrame,
) -> list[NseSecurity]:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError(
            "frame must be a pandas DataFrame."
        )

    normalized_columns = {
        str(column).strip().upper(): column
        for column in frame.columns
    }

    symbol_column = _find_column(
        normalized_columns,
        "SYMBOL",
    )

    name_column = _find_column(
        normalized_columns,
        "NAME OF COMPANY",
        "COMPANY NAME",
        "NAME",
    )

    series_column = _find_column(
        normalized_columns,
        "SERIES",
    )

    cleaned = frame[
        [
            symbol_column,
            name_column,
            series_column,
        ]
    ].copy()

    cleaned.columns = [
        "symbol",
        "name",
        "series",
    ]

    for column in [
        "symbol",
        "name",
        "series",
    ]:
        cleaned[column] = (
            cleaned[column]
            .astype(str)
            .str.strip()
        )

    cleaned = cleaned.loc[
        cleaned["series"].eq("EQ")
    ]

    cleaned = cleaned.loc[
        cleaned["symbol"].ne("")
        & cleaned["name"].ne("")
    ]

    cleaned = (
        cleaned
        .drop_duplicates(
            subset=["symbol"]
        )
        .sort_values("symbol")
    )

    return [
        NseSecurity(
            symbol=row.symbol,
            name=row.name,
            series=row.series,
        )
        for row in cleaned.itertuples(
            index=False
        )
    ]


def _find_column(
    columns: dict[str, object],
    *candidates: str,
):
    for candidate in candidates:
        if candidate in columns:
            return columns[candidate]

    raise ValueError(
        "Required NSE column is missing. "
        f"Expected one of: {', '.join(candidates)}."
    )