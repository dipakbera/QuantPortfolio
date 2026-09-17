import os


DEFAULT_API_URL = "http://127.0.0.1:8000"


def get_api_url() -> str:
    """
    Return the QuantPortfolio API URL.

    QUANTPORTFOLIO_API_URL can be used to override
    the local-development default.
    """
    value = os.getenv(
        "QUANTPORTFOLIO_API_URL",
        DEFAULT_API_URL,
    )

    value = value.strip()

    if not value:
        return DEFAULT_API_URL

    return value.rstrip("/")