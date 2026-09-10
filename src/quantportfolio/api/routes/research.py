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
from quantportfolio.api.comparison import (
    execute_strategy_comparison,
)
from quantportfolio.api.models import (
    ResearchRequest,
    ResearchResponse,
    StrategyComparisonRequest,
    StrategyComparisonResponse,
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

@router.post(
    "/compare",
    response_model=StrategyComparisonResponse,
)
def compare_research_strategies(
    request: StrategyComparisonRequest,
    data_source: DataSource = Depends(
        get_data_source
    ),
) -> StrategyComparisonResponse:
    try:
        return execute_strategy_comparison(
            request=request,
            data_source=data_source,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc