from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logger import logger
from app.db.enums.embedding_job_status import EmbeddingJobStatus
from app.db.models.embedding_job import EmbeddingJob
from app.exceptions.document import DocumentNotFoundException
from app.exceptions.embedding_job import (
    EmbeddingJobNotFoundException,
    EmbeddingJobNotRetryableException,
)
from app.repositories.document_chunk_repository import DocumentChunkRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.embedding_job_repository import EmbeddingJobRepository

settings = get_settings()

class EmbeddingJobService:
    def __init__(
        self,
        session: Session,
        embedding_job_repository: EmbeddingJobRepository,
        document_repository: DocumentRepository,
        document_chunk_repository: DocumentChunkRepository,
        embedding_model: str,
    ) -> None:
        self.session = session
        self.embedding_job_repository = embedding_job_repository
        self.document_repository = document_repository
        self.document_chunk_repository = document_chunk_repository
        self.embedding_model = embedding_model

    def start(self, document_id: UUID) -> EmbeddingJob:
        document = self.document_repository.get_by_id(document_id)

        if document is None:
            raise DocumentNotFoundException()

        existing_job = self.embedding_job_repository.get_active_for_document(
            document_id=document_id,
            embedding_model=self.embedding_model,
        )

        if existing_job is not None:
            logger.info(
                "embedding job already active for document %s (job=%s), returning existing job",
                document_id, existing_job.id,
            )
            return existing_job

        total_chunks = self.document_chunk_repository.count_by_document_id(
            document_id=document_id,
        )

        missing_chunks = self.document_chunk_repository.count_missing_embeddings(
            document_id=document_id,
            embedding_model=self.embedding_model,
        )

        job = EmbeddingJob(
            document_id=document_id,
            embedding_model=self.embedding_model,
            status=EmbeddingJobStatus.PENDING,
            total_chunks=total_chunks,
            batch_size=settings.embedding_batch_size,
        )

        self.embedding_job_repository.add(job)
        self.session.commit()
        self.session.refresh(job)

        logger.info(
            "embedding job %s created for document %s (total_chunks=%d, missing=%d)",
            job.id, document_id, total_chunks, missing_chunks,
        )

        if missing_chunks == 0:
            job.status = EmbeddingJobStatus.COMPLETED
            job.completed_chunks = total_chunks
            job.completed_at = datetime.now(timezone.utc)
            self.session.commit()
            logger.info("embedding job %s has nothing to do, marked COMPLETED", job.id)

        # Otherwise leave it PENDING: the row itself is the enqueue, the
        # worker will pick it up on its next poll via claim_next_job.

        return job

    def get_status(self, job_id: UUID) -> EmbeddingJob:
        job = self.embedding_job_repository.get_by_id(job_id)

        if job is None:
            raise EmbeddingJobNotFoundException()

        return job

    def retry(self, job_id: UUID) -> EmbeddingJob:
        job = self.get_status(job_id)

        if job.status != EmbeddingJobStatus.FAILED:
            raise EmbeddingJobNotRetryableException()

        job.status = EmbeddingJobStatus.RETRYING
        job.retry_count += 1
        job.error_message = None
        job.next_attempt_at = datetime.now(timezone.utc)
        self.session.commit()

        logger.info("embedding job %s re-queued for retry (attempt %d)", job.id, job.retry_count)

        return job
