from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.orm import Session

from app.db.enums.embedding_job_status import (
    EmbeddingJobStatus,
)
from app.db.models.embedding_job import (
    EmbeddingJob,
)

from app.repositories.base import (
    BaseRepository,
)

ACTIVE_STATUSES = (
    EmbeddingJobStatus.PENDING,
    EmbeddingJobStatus.PROCESSING,
    EmbeddingJobStatus.RETRYING,
)

class EmbeddingJobRepository(BaseRepository[EmbeddingJob]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, EmbeddingJob)

    def get_active_for_document(
        self,
        document_id: UUID,
        embedding_model: str,
    ) -> EmbeddingJob | None:
        stmt = (
            select(EmbeddingJob)
            .where(
                EmbeddingJob.document_id == document_id,
                EmbeddingJob.embedding_model == embedding_model,
                EmbeddingJob.status.in_(ACTIVE_STATUSES),
            )
        )

        return self.session.scalar(stmt)

    def claim_next_job(
        self,
        worker_id: str,
        lease_seconds: int,
    ) -> EmbeddingJob | None:
        now = datetime.now(timezone.utc)

        candidate = (
            select(EmbeddingJob.id)
            .where(
                or_(
                    and_(
                        EmbeddingJob.status.in_(
                            (EmbeddingJobStatus.PENDING, EmbeddingJobStatus.RETRYING)
                        ),
                        EmbeddingJob.next_attempt_at <= now,
                    ),
                    and_(
                        EmbeddingJob.status == EmbeddingJobStatus.PROCESSING,
                        EmbeddingJob.lease_expires_at < now,
                    ),
                )
            )
            .order_by(EmbeddingJob.created_at.asc())
            .with_for_update(skip_locked=True)
            .limit(1)
            .scalar_subquery()
        )

        stmt = (
            update(EmbeddingJob)
            .where(EmbeddingJob.id == candidate)
            .values(
                status=EmbeddingJobStatus.PROCESSING,
                locked_by=worker_id,
                lease_expires_at=now + timedelta(seconds=lease_seconds),
                started_at=func.coalesce(EmbeddingJob.started_at, now),
            )
            .returning(EmbeddingJob)
        )

        job = self.session.execute(stmt).scalar_one_or_none()
        self.session.commit()

        return job
