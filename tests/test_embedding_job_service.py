from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.enums.embedding_job_status import EmbeddingJobStatus
from app.db.models.document import Document

from tests.conftest import make_chunks

def test_start_job_returns_202_and_creates_job(
    client: TestClient,
    db_session: Session,
    document: Document,
):
    make_chunks(db_session, document, count=3)

    response = client.post(f"/api/v1/document/{document.id}/embeddings")

    assert response.status_code == 202

    body = response.json()["data"]
    assert body["status"] == EmbeddingJobStatus.PENDING.value
    assert "job_id" in body

def test_start_job_unknown_document_returns_404(client: TestClient):
    response = client.post(f"/api/v1/document/{uuid4()}/embeddings")

    assert response.status_code == 404

def test_start_job_duplicate_returns_existing_active_job(
    client: TestClient,
    db_session: Session,
    document: Document,
):
    make_chunks(db_session, document, count=3)

    first = client.post(f"/api/v1/document/{document.id}/embeddings")
    second = client.post(f"/api/v1/document/{document.id}/embeddings")

    assert first.status_code == 202
    assert second.status_code == 202
    assert first.json()["data"]["job_id"] == second.json()["data"]["job_id"]

def test_start_job_with_zero_chunks_completes_immediately(
    client: TestClient,
    document: Document,
):
    response = client.post(f"/api/v1/document/{document.id}/embeddings")

    assert response.status_code == 202
    job_id = response.json()["data"]["job_id"]

    status_response = client.get(f"/api/v1/embedding-jobs/{job_id}")
    body = status_response.json()["data"]

    assert body["status"] == EmbeddingJobStatus.COMPLETED.value
    assert body["total_chunks"] == 0
    assert body["progress_percentage"] == 100.0

def test_get_job_status_reports_progress(
    client: TestClient,
    db_session: Session,
    document: Document,
):
    make_chunks(db_session, document, count=4)

    create_response = client.post(f"/api/v1/document/{document.id}/embeddings")
    job_id = create_response.json()["data"]["job_id"]

    status_response = client.get(f"/api/v1/embedding-jobs/{job_id}")
    body = status_response.json()["data"]

    assert body["document_id"] == str(document.id)
    assert body["total_chunks"] == 4
    assert body["completed_chunks"] == 0
    assert body["progress_percentage"] == 0.0

def test_get_job_status_not_found(client: TestClient):
    response = client.get(f"/api/v1/embedding-jobs/{uuid4()}")

    assert response.status_code == 404

def test_retry_rejects_non_failed_job(
    client: TestClient,
    db_session: Session,
    document: Document,
):
    make_chunks(db_session, document, count=2)

    create_response = client.post(f"/api/v1/document/{document.id}/embeddings")
    job_id = create_response.json()["data"]["job_id"]

    retry_response = client.post(f"/api/v1/embedding-jobs/{job_id}/retry")

    assert retry_response.status_code == 409

def test_retry_requeues_failed_job(
    client: TestClient,
    db_session: Session,
    document: Document,
):
    make_chunks(db_session, document, count=2)

    create_response = client.post(f"/api/v1/document/{document.id}/embeddings")
    job_id = create_response.json()["data"]["job_id"]

    from app.db.models.embedding_job import EmbeddingJob

    job = db_session.get(EmbeddingJob, UUID(job_id))
    job.status = EmbeddingJobStatus.FAILED
    job.error_message = "boom"
    db_session.commit()

    retry_response = client.post(f"/api/v1/embedding-jobs/{job_id}/retry")

    assert retry_response.status_code == 200
    body = retry_response.json()["data"]
    assert body["status"] == EmbeddingJobStatus.RETRYING.value
