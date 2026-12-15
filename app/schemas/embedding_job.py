from datetime import datetime
from uuid import UUID

from pydantic import computed_field

from app.db.enums.embedding_job_status import EmbeddingJobStatus
from app.schemas.base import BaseSchema

class EmbeddingJobResponse(BaseSchema):
    id: UUID

    document_id: UUID

    status: EmbeddingJobStatus

    total_chunks: int

    completed_chunks: int

    failed_chunks: int

    created_at: datetime

    started_at: datetime | None

    completed_at: datetime | None

    @computed_field
    @property
    def progress_percentage(self) -> float:
        if self.total_chunks == 0:
            return 100.0 if self.status == EmbeddingJobStatus.COMPLETED else 0.0

        return round(
            (self.completed_chunks / self.total_chunks) * 100,
            2,
        )

class EmbeddingJobQueuedResponse(BaseSchema):
    job_id: UUID

    status: EmbeddingJobStatus

    message: str = "Embedding generation job queued successfully."
