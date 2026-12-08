from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.document_chunk import (
    DocumentChunk,
)
from app.repositories.base import (
    BaseRepository,
)

class DocumentChunkRepository(
    BaseRepository[DocumentChunk]
):
    def __init__(
        self,
        session: Session,
    ) -> None:
        super().__init__(
            session=session,
            model=DocumentChunk,
        )

    def get_by_document_id(
        self,
        document_id: UUID,
    ) -> list:
        stmt = (
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
            )
            .order_by(
                DocumentChunk.chunk_index.asc()
            )
        )

        return list(
            self.session.scalars(stmt).all()
        )