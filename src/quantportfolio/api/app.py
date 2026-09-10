from fastapi import FastAPI

from quantportfolio.api.routes.research import (
    router as research_router,
)


def create_app() -> FastAPI:
    application = FastAPI(
        title="QuantPortfolio API",
        version="0.1.0",
        description=(
            "HTTP API for portfolio research, "
            "optimization, backtesting, and analytics."
        ),
    )

    @application.get(
        "/health",
        tags=["system"],
    )
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "service": "quantportfolio",
        }

    application.include_router(
        research_router
    )

    return application


app = create_app()