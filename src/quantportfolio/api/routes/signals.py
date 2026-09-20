from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from quantportfolio.api.dependencies import (
    get_data_source,
)
from quantportfolio.api.models import (
    SignalAnalysisRequest,
    SignalAnalysisResponse,
)
from quantportfolio.api.signals import (
    execute_signal_analysis_request,
)
from quantportfolio.data.sources.base import (
    DataSource,
)


router = APIRouter(
    prefix="/signals",
    tags=["signals"],
)


@router.post(
    "/analyze",
    response_model=SignalAnalysisResponse,
)
def analyze_signal(
    request: SignalAnalysisRequest,
    data_source: DataSource = Depends(
        get_data_source
    ),
) -> SignalAnalysisResponse:
    try:
        return execute_signal_analysis_request(
            request=request,
            data_source=data_source,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc