from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.dependencies import (
    get_embedding_job_service,
)

from app.schemas.embedding_job import (
    EmbeddingJobQueuedResponse,
)

from app.schemas.response import (
    ApiResponse,
)

from app.services.embedding_job_service import (
    EmbeddingJobService,
)


router = APIRouter(
    tags=["Embeddings"],
)

@router.post(
    "/document/{document_id}/embeddings",
    response_model=ApiResponse[EmbeddingJobQueuedResponse],
    status_code=status.HTTP_202_ACCEPTED,
)
def generate_embedding(
    document_id: UUID,
    service: EmbeddingJobService = Depends(get_embedding_job_service)
):
    job = service.start(document_id=document_id)

    return ApiResponse(
        data=EmbeddingJobQueuedResponse(
            job_id=job.id,
            status=job.status,
        )
    )
