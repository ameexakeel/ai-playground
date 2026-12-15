from uuid import UUID
from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session

from app.db.models.chunk_embedding import (
    ChunkEmbedding,
)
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

    def count_by_document_id(
        self,
        document_id: UUID,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
        )

        return self.session.scalar(stmt) or 0

    def _missing_embeddings_filter(
        self,
        document_id: UUID,
        embedding_model: str,
    ):
        has_embedding = (
            exists()
            .where(
                ChunkEmbedding.chunk_id == DocumentChunk.id,
                ChunkEmbedding.embedding_model == embedding_model,
            )
        )

        return (
            DocumentChunk.document_id == document_id,
            ~has_embedding,
        )

    def get_missing_embeddings(
        self,
        document_id: UUID,
        embedding_model: str,
        limit: int,
    ) -> list[DocumentChunk]:
        stmt = (
            select(DocumentChunk)
            .where(
                *self._missing_embeddings_filter(
                    document_id,
                    embedding_model,
                )
            )
            .order_by(
                DocumentChunk.chunk_index.asc()
            )
            .limit(limit)
        )

        return list(
            self.session.scalars(stmt).all()
        )

    def count_missing_embeddings(
        self,
        document_id: UUID,
        embedding_model: str,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(DocumentChunk)
            .where(
                *self._missing_embeddings_filter(
                    document_id,
                    embedding_model,
                )
            )
        )

        return self.session.scalar(stmt) or 0