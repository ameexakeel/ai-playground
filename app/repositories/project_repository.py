from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.project import Project
from app.repositories.base import BaseRepository

class ProjectRepository(BaseRepository[Project]):
    def __init__(self, session: Session):
        super().__init__(
            session,
            Project
        )

    def get_by_name(
        self,
        name: str
    ) -> Project | None:
        stmt = select(Project).where(Project.name == name)
        return self.session.scalar(stmt)