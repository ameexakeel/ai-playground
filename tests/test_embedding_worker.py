import threading
from datetime import datetime, timedelta, timezone
from uuid import UUID

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.enums.embedding_job_status import EmbeddingJobStatus
from app.db.models.chunk_embedding import ChunkEmbedding
from app.db.models.document import Document
from app.db.models.document_chunk import DocumentChunk
from app.db.models.embedding_job import EmbeddingJob
from app.repositories.embedding_job_repository import EmbeddingJobRepository
from app.worker.embedding_worker import process_job

from tests.conftest import TestSessionLocal, make_chunks

MODEL = "bge-m3"
WORKER_ID = "test-worker"

def _create_job(
    session: Session,
    document: Document,
    total_chunks: int,
    batch_size: int = 10,
    status: EmbeddingJobStatus = EmbeddingJobStatus.PENDING,
    retry_count: int = 0,
    locked_by: str | None = None,
    lease_expires_at: datetime | None = None,
) -> EmbeddingJob:
    job = EmbeddingJob(
        document_id=document.id,
        embedding_model=MODEL,
        status=status,
        total_chunks=total_chunks,
        batch_size=batch_size,
        retry_count=retry_count,
        locked_by=locked_by,
        lease_expires_at=lease_expires_at,
    )
    session.add(job)
    session.commit()
    session.refresh(job)
    return job

# 1. Concurrent job claiming

def test_concurrent_claiming_only_one_worker_gets_the_job(db_session: Session, document: Document):
    make_chunks(db_session, document, count=2)
    job = _create_job(db_session, document, total_chunks=2)

    session_a = TestSessionLocal()
    session_b = TestSessionLocal()

    locked = threading.Event()
    release = threading.Event()

    def hold_lock():
        session_a.execute(
            select(EmbeddingJob.id).where(EmbeddingJob.id == job.id).with_for_update()
        ).one()
        locked.set()
        release.wait(timeout=5)
        session_a.rollback()

    try:
        holder = threading.Thread(target=hold_lock)
        holder.start()
        assert locked.wait(timeout=5)

        repo_b = EmbeddingJobRepository(session_b)
        claimed_while_locked = repo_b.claim_next_job(worker_id="worker-b", lease_seconds=300)
        assert claimed_while_locked is None  # SKIP LOCKED: row held by session_a

        release.set()
        holder.join(timeout=5)

        claimed_after_release = repo_b.claim_next_job(worker_id="worker-b", lease_seconds=300)
        assert claimed_after_release is not None
        assert claimed_after_release.id == job.id
    finally:
        session_a.close()
        session_b.close()

def test_claim_next_job_returns_none_when_nothing_eligible(db_session: Session):
    repo = EmbeddingJobRepository(db_session)
    assert repo.claim_next_job(worker_id=WORKER_ID, lease_seconds=300) is None

def test_claim_next_job_claims_only_once(db_session: Session, document: Document):
    make_chunks(db_session, document, count=2)
    _create_job(db_session, document, total_chunks=2)

    repo = EmbeddingJobRepository(db_session)
    first = repo.claim_next_job(worker_id=WORKER_ID, lease_seconds=300)
    second = repo.claim_next_job(worker_id=WORKER_ID, lease_seconds=300)

    assert first is not None
    assert second is None

# 2. Duplicate submissions are covered in tests/test_embedding_job_service.py
# (test_start_job_duplicate_returns_existing_active_job).

# 3. Batch processing

def test_processes_chunks_in_multiple_batches(db_session: Session, document: Document):
    make_chunks(db_session, document, count=5)
    job = _create_job(db_session, document, total_chunks=5, batch_size=2)

    process_job(db_session, job, WORKER_ID, lease_seconds=300)

    db_session.refresh(job)
    assert job.status == EmbeddingJobStatus.COMPLETED
    assert job.completed_chunks == 5
    assert job.completed_at is not None

    embedding_count = (
        db_session.query(ChunkEmbedding)
        .join(ChunkEmbedding.chunk)
        .filter(DocumentChunk.document_id == document.id)
        .count()
    )
    assert embedding_count == 5

# 4. Retries

def test_transient_failure_marks_job_retrying_and_releases_claim(
    db_session: Session,
    document: Document,
    monkeypatch: pytest.MonkeyPatch,
):
    make_chunks(db_session, document, count=2)
    job = _create_job(db_session, document, total_chunks=2)

    def failing_embed(self, texts):
        raise RuntimeError("ollama unavailable")

    monkeypatch.setattr("app.embeddings.bge_m3_provider.BgeM3Provider.embed", failing_embed)

    process_job(db_session, job, WORKER_ID, lease_seconds=300)

    db_session.refresh(job)
    assert job.status == EmbeddingJobStatus.RETRYING
    assert job.retry_count == 1
    assert job.locked_by is None
    assert job.lease_expires_at is None
    assert job.next_attempt_at > datetime.now(timezone.utc)
    assert job.error_message is not None

def test_exhausted_retries_marks_job_failed(
    db_session: Session,
    document: Document,
    monkeypatch: pytest.MonkeyPatch,
):
    make_chunks(db_session, document, count=2)
    # Default max retries is 3; one more failure exhausts it.
    job = _create_job(db_session, document, total_chunks=2, retry_count=2)

    def failing_embed(self, texts):
        raise RuntimeError("ollama unavailable")

    monkeypatch.setattr("app.embeddings.bge_m3_provider.BgeM3Provider.embed", failing_embed)

    process_job(db_session, job, WORKER_ID, lease_seconds=300)

    db_session.refresh(job)
    assert job.status == EmbeddingJobStatus.FAILED
    assert job.retry_count == 3

def test_vector_count_mismatch_fails_without_retry(
    db_session: Session,
    document: Document,
    monkeypatch: pytest.MonkeyPatch,
):
    make_chunks(db_session, document, count=2)
    job = _create_job(db_session, document, total_chunks=2)

    def bad_embed(self, texts):
        return [[0.1] * 8]  # fewer vectors than chunks

    monkeypatch.setattr("app.embeddings.bge_m3_provider.BgeM3Provider.embed", bad_embed)

    process_job(db_session, job, WORKER_ID, lease_seconds=300)

    db_session.refresh(job)
    assert job.status == EmbeddingJobStatus.FAILED
    assert job.retry_count == 0
    assert "vectors" in (job.error_message or "")

# 5. Partial recovery / resume -- also the regression test for the
# >100% progress bug (total_chunks must be the full chunk count).

def test_resumes_partially_completed_job_without_exceeding_total(
    db_session: Session,
    document: Document,
):
    chunks = make_chunks(db_session, document, count=4)

    for chunk in chunks[:2]:
        db_session.add(
            ChunkEmbedding(
                chunk_id=chunk.id,
                embedding_model=MODEL,
                dimensions=8,
                embedding=[0.1] * 8,
            )
        )
    db_session.commit()

    job = _create_job(db_session, document, total_chunks=4, batch_size=10)

    process_job(db_session, job, WORKER_ID, lease_seconds=300)

    db_session.refresh(job)
    assert job.status == EmbeddingJobStatus.COMPLETED
    assert job.completed_chunks == 4
    assert job.completed_chunks <= job.total_chunks

# 6. Worker crashes -- an abandoned PROCESSING job (expired lease) is reclaimed.

def test_claim_reclaims_job_with_expired_lease(db_session: Session, document: Document):
    make_chunks(db_session, document, count=2)
    job = _create_job(
        db_session, document, total_chunks=2,
        status=EmbeddingJobStatus.PROCESSING,
        locked_by="dead-worker",
        lease_expires_at=datetime.now(timezone.utc) - timedelta(seconds=10),
    )

    repo = EmbeddingJobRepository(db_session)
    reclaimed = repo.claim_next_job(worker_id="new-worker", lease_seconds=300)

    assert reclaimed is not None
    assert reclaimed.id == job.id
    assert reclaimed.locked_by == "new-worker"

def test_claim_does_not_reclaim_job_with_valid_lease(db_session: Session, document: Document):
    make_chunks(db_session, document, count=2)
    _create_job(
        db_session, document, total_chunks=2,
        status=EmbeddingJobStatus.PROCESSING,
        locked_by="alive-worker",
        lease_expires_at=datetime.now(timezone.utc) + timedelta(seconds=300),
    )

    repo = EmbeddingJobRepository(db_session)
    assert repo.claim_next_job(worker_id="new-worker", lease_seconds=300) is None

# 7. Successful completion, end-to-end through the API + worker.

def test_end_to_end_completion_via_api(client, db_session: Session, document: Document):
    make_chunks(db_session, document, count=3)

    create_response = client.post(f"/api/v1/document/{document.id}/embeddings")
    assert create_response.status_code == 202
    job_id = UUID(create_response.json()["data"]["job_id"])

    repo = EmbeddingJobRepository(db_session)
    job = repo.claim_next_job(worker_id=WORKER_ID, lease_seconds=300)
    assert job is not None and job.id == job_id

    process_job(db_session, job, WORKER_ID, lease_seconds=300)

    status_response = client.get(f"/api/v1/embedding-jobs/{job_id}")
    body = status_response.json()["data"]

    assert body["status"] == EmbeddingJobStatus.COMPLETED.value
    assert body["progress_percentage"] == 100.0
