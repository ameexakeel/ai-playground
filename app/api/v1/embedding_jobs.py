from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.dependencies import (
    get_embedding_job_service,
)

from app.schemas.embedding_job import (
    EmbeddingJobResponse,
)

from app.schemas.response import (
    ApiResponse,
)

from app.services.embedding_job_service import (
    EmbeddingJobService,
)


router = APIRouter(
    tags=["Embedding Jobs"],
)

@router.get(
    "/embedding-jobs/{job_id}",
    response_model=ApiResponse[EmbeddingJobResponse],
)
def get_embedding_job(
    job_id: UUID,
    service: EmbeddingJobService = Depends(get_embedding_job_service)
):
    job = service.get_status(job_id=job_id)

    return ApiResponse(
        data=EmbeddingJobResponse.model_validate(job)
    )

@router.post(
    "/embedding-jobs/{job_id}/retry",
    response_model=ApiResponse[EmbeddingJobResponse],
)
def retry_embedding_job(
    job_id: UUID,
    service: EmbeddingJobService = Depends(get_embedding_job_service)
):
    job = service.retry(job_id=job_id)

    return ApiResponse(
        data=EmbeddingJobResponse.model_validate(job)
    )
