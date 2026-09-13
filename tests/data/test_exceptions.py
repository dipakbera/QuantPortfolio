from quantportfolio.data.exceptions import (
    DataSourceError,
    DataSourceUnavailableError,
    SymbolDataUnavailableError,
)


def test_data_source_unavailable_error_is_data_source_error():
    error = DataSourceUnavailableError(
        "Yahoo Finance unavailable."
    )

    assert isinstance(
        error,
        DataSourceError,
    )


def test_symbol_data_unavailable_error_is_data_source_error():
    error = SymbolDataUnavailableError(
        [
            "AAA",
            "BBB",
        ]
    )

    assert isinstance(
        error,
        DataSourceError,
    )


def test_symbol_data_unavailable_error_preserves_symbols():
    error = SymbolDataUnavailableError(
        [
            "AAA",
            "BBB",
        ]
    )

    assert error.symbols == [
        "AAA",
        "BBB",
    ]


def test_symbol_data_unavailable_error_has_clear_message():
    error = SymbolDataUnavailableError(
        [
            "AAA",
            "BBB",
        ]
    )

    assert str(error) == (
        "Market data is unavailable for "
        "the following symbol(s): "
        "AAA, BBB."
    )