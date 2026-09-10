import pytest
from fastapi import FastAPI
from httpx2 import (
    ASGITransport,
    AsyncClient,
)

from quantportfolio.api.app import (
    app,
    create_app,
)


def test_create_app_returns_fastapi_application():
    result = create_app()

    assert isinstance(
        result,
        FastAPI,
    )


@pytest.mark.anyio
async def test_health_endpoint_returns_ok():
    transport = ASGITransport(
        app=app,
    )

    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        response = await client.get(
            "/health"
        )

    assert response.status_code == 200

    assert response.json() == {
        "status": "ok",
        "service": "quantportfolio",
    }


@pytest.mark.anyio
async def test_openapi_document_is_available():
    transport = ASGITransport(
        app=app,
    )

    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        response = await client.get(
            "/openapi.json"
        )

    assert response.status_code == 200

    document = response.json()

    assert document["info"]["title"] == (
        "QuantPortfolio API"
    )