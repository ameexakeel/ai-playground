from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.chunk_embedding import (
    ChunkEmbedding,
)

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