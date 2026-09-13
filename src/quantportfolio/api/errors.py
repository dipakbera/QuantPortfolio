from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from quantportfolio.data.exceptions import (
    DataSourceUnavailableError,
    SymbolDataUnavailableError,
)


def register_exception_handlers(
    app: FastAPI,
) -> None:
    @app.exception_handler(
        SymbolDataUnavailableError
    )
    async def handle_symbol_data_unavailable(
        request: Request,
        exc: SymbolDataUnavailableError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={
                "error": (
                    "symbol_data_unavailable"
                ),
                "message": str(exc),
                "symbols": exc.symbols,
            },
        )

    @app.exception_handler(
        DataSourceUnavailableError
    )
    async def handle_data_source_unavailable(
        request: Request,
        exc: DataSourceUnavailableError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={
                "error": (
                    "data_source_unavailable"
                ),
                "message": str(exc),
                "symbols": None,
            },
        )