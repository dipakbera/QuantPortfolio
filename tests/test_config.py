from quantportfolio.config import (
    DEFAULT_API_URL,
    get_api_url,
)


def test_api_url_defaults_to_local_api(
    monkeypatch,
):
    monkeypatch.delenv(
        "QUANTPORTFOLIO_API_URL",
        raising=False,
    )

    assert get_api_url() == (
        DEFAULT_API_URL
    )


def test_api_url_can_be_overridden(
    monkeypatch,
):
    monkeypatch.setenv(
        "QUANTPORTFOLIO_API_URL",
        "http://api:8000",
    )

    assert get_api_url() == (
        "http://api:8000"
    )


def test_api_url_removes_trailing_slash(
    monkeypatch,
):
    monkeypatch.setenv(
        "QUANTPORTFOLIO_API_URL",
        "https://example.com/",
    )

    assert get_api_url() == (
        "https://example.com"
    )


def test_empty_api_url_uses_default(
    monkeypatch,
):
    monkeypatch.setenv(
        "QUANTPORTFOLIO_API_URL",
        "   ",
    )

    assert get_api_url() == (
        DEFAULT_API_URL
    )