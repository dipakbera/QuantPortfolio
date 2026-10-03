from io import StringIO

import httpx2
import pandas as pd

from quantportfolio.data.universe.nse import (
    NseSecurity,
    build_nse_equity_universe,
)


NSE_EQUITY_CSV_URL = (
    "https://archives.nseindia.com/content/equities/"
    "EQUITY_L.csv"
)


def load_nse_equity_universe(
    *,
    timeout: float = 20.0,
) -> list[NseSecurity]:
    response = httpx2.get(
        NSE_EQUITY_CSV_URL,
        timeout=timeout,
    )

    response.raise_for_status()

    frame = pd.read_csv(
        StringIO(response.text)
    )

    return build_nse_equity_universe(
        frame
    )