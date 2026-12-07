from collections.abc import Generator
from fastapi import Depends
from sqlalchemy.orm import Session
from pathlib import Path

from app.db.session import SessionLocal
from app.repositories.project_repository import ProjectRepository
from app.repositories.document_repository import DocumentRepository

from app.services.project_service import ProjectService
from app.services.document_service import DocumentService
from app.storage.local import LocalStorageProvider

from app.repositories.document_content_repository import (
    DocumentContentRepository,
)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

def get_project_repository(
    db: Session = Depends(get_db)
) -> ProjectRepository:
    return ProjectRepository(db)

def get_storage_provider() -> LocalStorageProvider:
    return LocalStorageProvider(
        root_directory=Path(
            "storage/uploads"
        )
    )

def get_document_repository(
    db: Session = Depends(get_db),
) -> DocumentRepository:
    return DocumentRepository(
        session=db,
    )

def get_project_service(
    db: Session =Depends(get_db),
    project_repositort: ProjectRepository = Depends(get_project_repository),
    document_repository: DocumentRepository = Depends(get_document_repository),
    storage_provider: LocalStorageProvider = Depends(get_storage_provider),
) -> ProjectService:
    return ProjectService(db, project_repositort, document_repository, storage_provider)

def get_document_content_repository(
    db: Session = Depends(get_db),
) -> DocumentContentRepository:
    return DocumentContentRepository(
        session=db,
    )

def get_document_service(
    db: Session = Depends(get_db),
    project_repository: ProjectRepository = Depends(
        get_project_repository,
    ),
    document_repository: DocumentRepository = Depends(
        get_document_repository,
    ),
    document_content_repository: DocumentContentRepository = Depends(
        get_document_content_repository,
    ),
    storage_provider: LocalStorageProvider = Depends(
        get_storage_provider,
    ),
) -> DocumentService:
    return DocumentService(
        session=db,
        project_repository=project_repository,
        document_repository=document_repository,
        document_content_repository=document_content_repository,
        storage_provider=storage_provider,
    )