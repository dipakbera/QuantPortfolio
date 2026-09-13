import pytest

from quantportfolio.ui.client import (
    ApiClientError,
    compare_strategies,
    run_research,
)


class FakeResponse:
    def __init__(
        self,
        status_code,
        payload=None,
        text="",
    ):
        self.status_code = (
            status_code
        )
        self._payload = payload
        self.text = text

    def json(self):
        if isinstance(
            self._payload,
            Exception,
        ):
            raise self._payload

        return self._payload


def test_run_research_surfaces_symbol_error(
    monkeypatch,
):
    response = FakeResponse(
        status_code=400,
        payload={
            "error": (
                "symbol_data_unavailable"
            ),
            "message": (
                "Market data is unavailable "
                "for the following symbol(s): "
                "BAD_SYMBOL."
            ),
            "symbols": [
                "BAD_SYMBOL",
            ],
        },
    )

    monkeypatch.setattr(
        "quantportfolio.ui.client.httpx2.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        ApiClientError,
    ) as exc_info:
        run_research(
            payload={}
        )

    error = exc_info.value

    assert error.status_code == 400
    assert (
        error.error
        == "symbol_data_unavailable"
    )
    assert error.symbols == [
        "BAD_SYMBOL",
    ]

    assert (
        "BAD_SYMBOL"
        in str(error)
    )


def test_run_research_surfaces_provider_error(
    monkeypatch,
):
    response = FakeResponse(
        status_code=503,
        payload={
            "error": (
                "data_source_unavailable"
            ),
            "message": (
                "Yahoo Finance is unavailable."
            ),
            "symbols": None,
        },
    )

    monkeypatch.setattr(
        "quantportfolio.ui.client.httpx2.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        ApiClientError,
    ) as exc_info:
        run_research(
            payload={}
        )

    error = exc_info.value

    assert error.status_code == 503
    assert (
        error.error
        == "data_source_unavailable"
    )

    assert str(error) == (
        "Yahoo Finance is unavailable."
    )


def test_compare_strategies_handles_validation_detail(
    monkeypatch,
):
    response = FakeResponse(
        status_code=422,
        payload={
            "detail": (
                "Invalid request."
            ),
        },
    )

    monkeypatch.setattr(
        "quantportfolio.ui.client.httpx2.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        ApiClientError,
        match=(
            "Strategy comparison failed"
        ),
    ):
        compare_strategies(
            payload={}
        )


def test_run_research_handles_non_json_error(
    monkeypatch,
):
    response = FakeResponse(
        status_code=500,
        payload=ValueError(
            "not json"
        ),
        text=(
            "Internal Server Error"
        ),
    )

    monkeypatch.setattr(
        "quantportfolio.ui.client.httpx2.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        ApiClientError,
        match=(
            "Internal Server Error"
        ),
    ):
        run_research(
            payload={}
        )