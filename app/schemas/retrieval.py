from uuid import UUID

from pydantic import BaseModel, Field

class RetrievalRequest(BaseModel):
    query: str = Field(
        min_length=2,
        max_length=2000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    project_id: UUID | None = None
    document_id: UUID | None = None

class RetrievalResult(BaseModel):
    chunk_id: UUID
    document_id: UUID
    chunk_index: int
    content: str
    similarity_score: float
    page_number: int | None

class RetrievalResponse(BaseModel):
    query: str
    embedding_model: str
    results: list[RetrievalResult]