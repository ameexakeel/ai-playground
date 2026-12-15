import os
import signal
import socket
import time
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logger import logger
from app.db.enums.embedding_job_status import EmbeddingJobStatus
from app.db.models.chunk_embedding import ChunkEmbedding
from app.db.models.embedding_job import EmbeddingJob
from app.db.session import SessionLocal
from app.embeddings.bge_m3_provider import BgeM3Provider
from app.repositories.chunk_embedding_repository import ChunkEmbeddingRepository
from app.repositories.document_chunk_repository import DocumentChunkRepository
from app.repositories.embedding_job_repository import EmbeddingJobRepository

settings = get_settings()

_shutdown_requested = False

def _handle_shutdown_signal(signum, frame) -> None:
    global _shutdown_requested
    _shutdown_requested = True

def worker_identity() -> str:
    return f"{socket.gethostname()}-{os.getpid()}"

def _release_for_retry(
    job: EmbeddingJob,
    session: Session,
    error_message: str,
    retry_backoff_seconds: int,
    max_retries: int,
) -> None:
    job.retry_count += 1

    if job.retry_count >= max_retries:
        job.status = EmbeddingJobStatus.FAILED
    else:
        job.status = EmbeddingJobStatus.RETRYING
        job.next_attempt_at = datetime.now(timezone.utc) + timedelta(
            seconds=retry_backoff_seconds * (2 ** (job.retry_count - 1))
        )

    job.error_message = error_message[:2000]
    job.locked_by = None
    job.lease_expires_at = None
    session.commit()

def _fail_permanently(job: EmbeddingJob, session: Session, error_message: str) -> None:
    job.status = EmbeddingJobStatus.FAILED
    job.error_message = error_message[:2000]
    job.locked_by = None
    job.lease_expires_at = None
    session.commit()

def process_job(
    session: Session,
    job: EmbeddingJob,
    worker_id: str,
    lease_seconds: int,
) -> None:
    chunk_repository = DocumentChunkRepository(session)
    embedding_repository = ChunkEmbeddingRepository(session)
    provider = BgeM3Provider()

    logger.info(
        "embedding job %s started for document %s (model=%s, batch_size=%d) by worker %s",
        job.id, job.document_id, job.embedding_model, job.batch_size, worker_id,
    )

    while True:
        batch = chunk_repository.get_missing_embeddings(
            document_id=job.document_id,
            embedding_model=job.embedding_model,
            limit=job.batch_size,
        )

        if not batch:
            break

        texts = [chunk.content for chunk in batch]
        chunk_ids = [chunk.id for chunk in batch]

        # Close out the read's implicit transaction before the (potentially
        # slow) Ollama call, so no DB transaction sits open during inference.
        session.commit()

        logger.info("embedding job %s processing batch of %d chunks", job.id, len(batch))

        try:
            vectors = provider.embed(texts)
        except Exception as exc:
            logger.warning("embedding job %s batch failed: %s", job.id, exc)
            _release_for_retry(
                job, session, str(exc),
                settings.embedding_job_retry_backoff_seconds,
                settings.embedding_job_max_retries,
            )
            return

        if len(vectors) != len(chunk_ids):
            _fail_permanently(
                job, session,
                f"Embedding provider returned {len(vectors)} vectors for {len(chunk_ids)} chunks",
            )
            logger.error("embedding job %s failed validation: vector/chunk count mismatch", job.id)
            return

        entities = [
            ChunkEmbedding(
                chunk_id=chunk_id,
                embedding_model=job.embedding_model,
                dimensions=len(vector),
                embedding=vector,
            )
            for chunk_id, vector in zip(chunk_ids, vectors)
        ]

        try:
            embedding_repository.bulk_insert_ignore_conflicts(entities)
            job.completed_chunks = embedding_repository.count_for_document(
                document_id=job.document_id,
                embedding_model=job.embedding_model,
            )
            # Heartbeat: renew the lease now that we're still alive and making progress.
            job.lease_expires_at = datetime.now(timezone.utc) + timedelta(seconds=lease_seconds)
            session.commit()
        except Exception as exc:
            session.rollback()
            logger.warning("embedding job %s failed to persist batch: %s", job.id, exc)
            _release_for_retry(
                job, session, str(exc),
                settings.embedding_job_retry_backoff_seconds,
                settings.embedding_job_max_retries,
            )
            return

        logger.info(
            "embedding job %s progress: %d/%d chunks",
            job.id, job.completed_chunks, job.total_chunks,
        )

        if _shutdown_requested:
            logger.info(
                "embedding job %s: shutdown requested, leaving job PROCESSING for resume",
                job.id,
            )
            return

    job.status = EmbeddingJobStatus.COMPLETED
    job.completed_at = datetime.now(timezone.utc)
    job.locked_by = None
    job.lease_expires_at = None
    session.commit()

    logger.info("embedding job %s completed", job.id)

def run_worker(
    poll_interval_seconds: int | None = None,
    lease_seconds: int | None = None,
) -> None:
    poll_interval_seconds = poll_interval_seconds or settings.embedding_worker_poll_interval_seconds
    lease_seconds = lease_seconds or settings.embedding_job_lease_seconds
    worker_id = worker_identity()

    signal.signal(signal.SIGINT, _handle_shutdown_signal)
    signal.signal(signal.SIGTERM, _handle_shutdown_signal)

    logger.info(
        "embedding worker %s starting (poll_interval=%ds, lease=%ds)",
        worker_id, poll_interval_seconds, lease_seconds,
    )

    while not _shutdown_requested:
        session = SessionLocal()

        try:
            job_repository = EmbeddingJobRepository(session)
            job = job_repository.claim_next_job(
                worker_id=worker_id,
                lease_seconds=lease_seconds,
            )

            if job is None:
                session.close()
                time.sleep(poll_interval_seconds)
                continue

            process_job(session, job, worker_id, lease_seconds)
        finally:
            session.close()

    logger.info("embedding worker %s shut down", worker_id)

if __name__ == "__main__":
    run_worker()
