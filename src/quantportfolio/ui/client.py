from typing import Any

import httpx2


DEFAULT_API_URL = "http://127.0.0.1:8000"


def check_api_health(
    api_url: str = DEFAULT_API_URL,
) -> dict[str, Any]:
    response = httpx2.get(
        f"{api_url}/health",
        timeout=10.0,
    )

    response.raise_for_status()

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

    if response.status_code >= 400:
        try:
            detail = response.json().get(
                "detail",
                response.text,
            )
        except Exception:
            detail = response.text

        raise RuntimeError(
            f"Research request failed: {detail}"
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

    if response.status_code >= 400:
        try:
            detail = response.json().get(
                "detail",
                response.text,
            )
        except Exception:
            detail = response.text

        raise RuntimeError(
            f"Strategy comparison failed: {detail}"
        )

    return response.json()