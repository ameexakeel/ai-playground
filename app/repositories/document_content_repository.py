from sqlalchemy.orm import Session

from app.db.models.document_content import (
    DocumentContent,
)
from app.repositories.base import (
    BaseRepository,
)

class DocumentContentRepository(
    BaseRepository[DocumentContent]
):
    def __init__(
        self,
        session: Session,
    ) -> None:
        super().__init__(
            session=session,
            model=DocumentContent,
        )