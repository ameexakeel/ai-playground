from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.document import Document
from app.repositories.base import BaseRepository

class DocumentRepository(BaseRepository[Document]):
    def __init__(self, session: Session):
        super().__init__(session, Document)

    def get_by_project_id(
        self,
        project_id: UUID
    ) -> list[Document]:
        stmt =(
            select(Document)
            .where(Document.project_id == project_id)
            .order_by(Document.created_at.desc())
        )

        return list(self.session.scalars(stmt).all())