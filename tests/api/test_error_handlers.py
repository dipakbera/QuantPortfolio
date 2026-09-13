import pytest
from fastapi import FastAPI
from httpx2 import (
    ASGITransport,
    AsyncClient,
)

from quantportfolio.api.errors import (
    register_exception_handlers,
)
from quantportfolio.data.exceptions import (
    DataSourceUnavailableError,
    SymbolDataUnavailableError,
)


def _build_app() -> FastAPI:
    app = FastAPI()

    register_exception_handlers(
        app
    )

    @app.get(
        "/provider-error"
    )
    def provider_error():
        raise DataSourceUnavailableError(
            "Yahoo Finance is unavailable."
        )

    @app.get(
        "/symbol-error"
    )
    def symbol_error():
        raise SymbolDataUnavailableError(
            [
                "BAD_SYMBOL",
            ]
        )

    return app


@pytest.mark.anyio
async def test_data_source_unavailable_returns_503():
    app = _build_app()

    transport = ASGITransport(
        app=app
    )

    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        response = await client.get(
            "/provider-error"
        )

    assert response.status_code == 503


@pytest.mark.anyio
async def test_data_source_unavailable_returns_structured_error():
    app = _build_app()

    transport = ASGITransport(
        app=app
    )

    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        response = await client.get(
            "/provider-error"
        )

    assert response.json() == {
        "error": (
            "data_source_unavailable"
        ),
        "message": (
            "Yahoo Finance is unavailable."
        ),
        "symbols": None,
    }


@pytest.mark.anyio
async def test_symbol_data_unavailable_returns_400():
    app = _build_app()

    transport = ASGITransport(
        app=app
    )

    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        response = await client.get(
            "/symbol-error"
        )

    assert response.status_code == 400


@pytest.mark.anyio
async def test_symbol_data_unavailable_returns_symbols():
    app = _build_app()

    transport = ASGITransport(
        app=app
    )

    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        response = await client.get(
            "/symbol-error"
        )

    payload = response.json()

    assert payload[
        "error"
    ] == "symbol_data_unavailable"

    assert payload[
        "symbols"
    ] == [
        "BAD_SYMBOL",
    ]

    assert (
        "BAD_SYMBOL"
        in payload["message"]
    )