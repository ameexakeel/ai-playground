from sqlalchemy.orm import Session

from app.db.models.chunk_embedding import ChunkEmbedding
from app.repositories.base import BaseRepository

class ChunkEmbeddingRepository(BaseRepository[ChunkEmbedding]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, ChunkEmbedding)