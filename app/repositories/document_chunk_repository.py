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