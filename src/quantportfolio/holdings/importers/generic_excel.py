import pandas as pd

from quantportfolio.holdings.models import (
    ImportedHolding,
)


EXPECTED_COLUMNS = {
    "stock name": "stock_name",
    "quantity": "quantity",
    "average buy price": (
        "average_buy_price"
    ),
    "buy value": "buy_value",
}


def parse_holdings_frame(
    frame: pd.DataFrame,
) -> list[ImportedHolding]:
    if not isinstance(
        frame,
        pd.DataFrame,
    ):
        raise TypeError(
            "frame must be a pandas DataFrame."
        )

    normalized_columns = {
        str(column).strip().lower(): column
        for column in frame.columns
    }

    missing_columns = [
        column
        for column
        in EXPECTED_COLUMNS
        if column
        not in normalized_columns
    ]

    if missing_columns:
        raise ValueError(
            "Holdings statement is missing "
            "required column(s): "
            + ", ".join(
                missing_columns
            )
            + "."
        )

    selected = frame[
        [
            normalized_columns[
                "stock name"
            ],
            normalized_columns[
                "quantity"
            ],
            normalized_columns[
                "average buy price"
            ],
            normalized_columns[
                "buy value"
            ],
        ]
    ].copy()

    selected.columns = [
        "stock_name",
        "quantity",
        "average_buy_price",
        "buy_value",
    ]

    selected = selected.dropna(
        how="all"
    )

    holdings = []

    for row in selected.itertuples(
        index=False
    ):
        holdings.append(
            ImportedHolding(
                stock_name=str(
                    row.stock_name
                ),
                quantity=float(
                    row.quantity
                ),
                average_buy_price=float(
                    row.average_buy_price
                ),
                buy_value=float(
                    row.buy_value
                ),
            )
        )

    return holdings