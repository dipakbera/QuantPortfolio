from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from quantportfolio.api.dependencies import (
    get_data_source,
)
from quantportfolio.api.models import (
    ResearchRequest,
    ResearchResponse,
)
from quantportfolio.api.research import (
    execute_research_request,
)
from quantportfolio.data.sources.base import (
    DataSource,
)


router = APIRouter(
    prefix="/research",
    tags=["research"],
)


@router.post(
    "/run",
    response_model=ResearchResponse,
)
def run_research(
    request: ResearchRequest,
    data_source: DataSource = Depends(
        get_data_source
    ),
) -> ResearchResponse:
    try:
        return execute_research_request(
            request=request,
            data_source=data_source,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc