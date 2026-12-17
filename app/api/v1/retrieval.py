from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.retrieval import RetrievalRequest, RetrievalResponse
from app.schemas.response import ApiResponse

from app.api.dependencies import get_retrieval_service
from app.services.retrieval_service import RetrievalService

router = APIRouter(
    prefix="/retrieval",
    tags=["Retrival"]
)

@router.post(
    "/search",
    response_model=ApiResponse[RetrievalResponse]
)
def search_documents(
    payload: RetrievalRequest,
    service: Annotated[
        RetrievalService,
        Depends(get_retrieval_service)
    ]
):
    result = service.search(payload)

    return ApiResponse(
        data=result
    )
