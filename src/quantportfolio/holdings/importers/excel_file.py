from pathlib import Path

import pandas as pd

from quantportfolio.holdings.importers.generic_excel import (
    parse_holdings_frame,
)
from quantportfolio.holdings.models import (
    ImportedHolding,
)


def load_holdings_excel(
    path: str | Path,
    *,
    sheet_name: str | int = 0,
) -> list[ImportedHolding]:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Holdings file does not exist: {file_path}"
        )

    if file_path.suffix.lower() != ".xlsx":
        raise ValueError(
            "Holdings file must be an .xlsx file."
        )

    frame = pd.read_excel(
        file_path,
        sheet_name=sheet_name,
    )

    return parse_holdings_frame(
        frame
    )