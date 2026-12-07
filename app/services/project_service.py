from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.project import Project
from app.repositories.project_repository import ProjectRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.project import ProjectCreate, ProjectResponse
from app.exceptions.project import ProjectNotFoundException
from app.storage.provider import StorageProvider

class ProjectService:
    def __init__(
        self,
        session: Session,
        repository: ProjectRepository,
        document_repository: DocumentRepository,
        storage_provider: StorageProvider

    ):
        self.session = session
        self.repository = repository
        self.document_repository = document_repository
        self.storage_provider = storage_provider

    def create(self, payload: ProjectCreate) -> Project:
        project = Project(
            name = payload.name,
            description = payload.description
        )

        self.repository.add(project)

        self.session.commit()
        self.session.refresh(project)

        return project

    def get_all(self) -> list:
        return self.repository.get_all()

    def get(self, entity_id: UUID) -> Project | None:
        project = self.repository.get_by_id(entity_id)

        if project is None:
            raise ProjectNotFoundException()

        return project

    def delete(self, entity_id: UUID) -> None:
        project = self.get(entity_id)

        documents = self.document_repository.get_by_project_id(entity_id)

        for document in documents:
            self.storage_provider.delete(document.file_path)

        self.repository.delete(project)
        self.session.commit()

