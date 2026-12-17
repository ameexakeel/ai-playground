from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.db.models.chunk_embedding import (
    ChunkEmbedding,
)
from app.db.models.document_chunk import (
    DocumentChunk,
)

from app.db.models.document import Document

from app.repositories.base import (
    BaseRepository,
)

class ChunkEmbeddingRepository(BaseRepository[ChunkEmbedding]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, ChunkEmbedding)

    def get_by_chunk_id(
        self,
        chunk_id: UUID
    ) -> ChunkEmbedding | None:
        stmt = (
            select(ChunkEmbedding).where(ChunkEmbedding.chunk_id == chunk_id)
        )

        return self.session.scalar(statement=stmt)

    def bulk_insert_ignore_conflicts(
        self,
        entities: list[ChunkEmbedding],
    ) -> int:
        if not entities:
            return 0

        stmt = (
            pg_insert(ChunkEmbedding)
            .values(
                [
                    {
                        "id": entity.id or uuid4(),
                        "chunk_id": entity.chunk_id,
                        "embedding_model": entity.embedding_model,
                        "dimensions": entity.dimensions,
                        "embedding": entity.embedding,
                    }
                    for entity in entities
                ]
            )
            .on_conflict_do_nothing(
                constraint="uq_chunk_embedding_model",
            )
            .returning(ChunkEmbedding.id)
        )

        result = self.session.execute(stmt)

        return len(result.fetchall())

    def count_for_document(
        self,
        document_id: UUID,
        embedding_model: str,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(ChunkEmbedding)
            .join(
                DocumentChunk,
                DocumentChunk.id == ChunkEmbedding.chunk_id,
            )
            .where(
                DocumentChunk.document_id == document_id,
                ChunkEmbedding.embedding_model == embedding_model,
            )
        )

        return self.session.scalar(stmt) or 0

    def search_similar(
        self,
        query_vector: list[float],
        embedding_model: str,
        top_k: int = 5,
        project_id: UUID | None = None,
        document_id: UUID | None = None
    ) -> list[tuple[DocumentChunk, float]]:
        
        distance = ChunkEmbedding.embedding.cosine_distance(query_vector)

        stmt = (
            select(
                DocumentChunk,
                distance.label("distance")
            )
            .join(
                ChunkEmbedding,
                ChunkEmbedding.chunk_id == DocumentChunk.id
            )
            .join(
                Document,
                Document.id == DocumentChunk.document_id
            )
            .where(
                ChunkEmbedding.embedding_model == embedding_model
            )
        )

        if project_id is not None:
            stmt = stmt.where(
                Document.project_id == project_id
            )

        if document_id is not None:
            stmt = stmt.where(
                DocumentChunk.document_id == document_id
            )

        stmt = stmt.order_by(distance.asc()).limit(top_k)

        rows = self.session.execute(stmt).all()

        return [
            (chunk, 1.0 - distance_value)
            for chunk, distance_value in rows
        ]