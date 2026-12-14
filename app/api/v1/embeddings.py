from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.dependencies import (
    get_embedding_service,
)

from app.schemas.response import (
    ApiResponse,
)

from app.services.embedding_service import (
    EmbeddingService,
)


router = APIRouter(
    tags=["Embeddings"],
)

@router.post(
    "/document/{document_id}/embeddings",
    response_model=ApiResponse[dict]
)
def generate_embedding(
    document_id: UUID,
    service: EmbeddingService = Depends(get_embedding_service)
):
    embeddings = service.generate_document_embeddings(document_id=document_id)

    return ApiResponse(
        data={
            "document_id": document_id,
            "embedding_count": len(embeddings)
        }
    )