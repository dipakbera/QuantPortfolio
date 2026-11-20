from typing import Any

import httpx2


# DEFAULT_API_URL = "http://127.0.0.1:8000"
from quantportfolio.config import (
    get_api_url,
)
DEFAULT_API_URL = get_api_url()

class ApiClientError(RuntimeError):
    """
    Error returned by the QuantPortfolio API.
    """

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        error: str | None = None,
        symbols: list[str] | None = None,
    ) -> None:
        super().__init__(message)

        self.status_code = status_code
        self.error = error
        self.symbols = symbols


def _raise_api_error(
    response: Any,
    *,
    fallback_prefix: str,
) -> None:
    if response.status_code < 400:
        return

    try:
        payload = response.json()
    except Exception:
        payload = None

    if isinstance(
        payload,
        dict,
    ):
        message = payload.get(
            "message"
        )

        error = payload.get(
            "error"
        )

        symbols = payload.get(
            "symbols"
        )

        if message:
            raise ApiClientError(
                message,
                status_code=(
                    response.status_code
                ),
                error=error,
                symbols=symbols,
            )

        detail = payload.get(
            "detail"
        )

        if detail:
            raise ApiClientError(
                f"{fallback_prefix}: {detail}",
                status_code=(
                    response.status_code
                ),
            )

    text = getattr(
        response,
        "text",
        "",
    )

    raise ApiClientError(
        (
            f"{fallback_prefix}: "
            f"{text or 'Unknown API error.'}"
        ),
        status_code=(
            response.status_code
        ),
    )


def check_api_health(
    api_url: str = DEFAULT_API_URL,
) -> dict[str, Any]:
    response = httpx2.get(
        f"{api_url}/health",
        timeout=10.0,
    )

    _raise_api_error(
        response,
        fallback_prefix=(
            "Health check failed"
        ),
    )

    return response.json()


def run_research(
    payload: dict[str, Any],
    api_url: str = DEFAULT_API_URL,
) -> dict[str, Any]:
    response = httpx2.post(
        f"{api_url}/research/run",
        json=payload,
        timeout=120.0,
    )

    _raise_api_error(
        response,
        fallback_prefix=(
            "Research request failed"
        ),
    )

    return response.json()


def compare_strategies(
    payload: dict[str, Any],
    api_url: str = DEFAULT_API_URL,
) -> dict[str, Any]:
    response = httpx2.post(
        f"{api_url}/research/compare",
        json=payload,
        timeout=180.0,
    )

    _raise_api_error(
        response,
        fallback_prefix=(
            "Strategy comparison failed"
        ),
    )

    return response.json()

def analyze_stock_signal(
    payload: dict[str, Any],
    api_url: str = DEFAULT_API_URL,
) -> dict[str, Any]:
    response = httpx2.post(
        f"{api_url}/signals/analyze",
        json=payload,
        timeout=120.0,
    )

    _raise_api_error(
        response,
        fallback_prefix=(
            "Stock signal analysis failed"
        ),
    )

    return response.json()