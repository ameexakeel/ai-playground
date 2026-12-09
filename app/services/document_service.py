from pathlib import Path
from uuid import UUID, uuid4

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.storage.provider import StorageProvider
from app.db.enums.document_status import DocumentStatus

from app.db.models.document import Document
from app.db.models.project import Project

from app.exceptions.document import (
    DocumentNotFoundException,
)
from app.exceptions.project import (
    ProjectNotFoundException,
)
from app.repositories.document_repository import (
    DocumentRepository,
)
from app.repositories.project_repository import (
    ProjectRepository,
)

from app.db.models.document_content import (
    DocumentContent,
)

from app.document_processing.pdf_extractor import (
    PDFExtractor,
)

from app.repositories.document_content_repository import (
    DocumentContentRepository,
)

from app.document_processing.text_normalizer import (
    TextNormalizer
)

from app.services.chunk_service import (
    ChunkService,
)

class DocumentService:

    def __init__(
        self,
        session: Session,
        project_repository: ProjectRepository,
        document_repository: DocumentRepository,
        document_content_repository: DocumentContentRepository,
        storage_provider: StorageProvider,
        chunk_service: ChunkService
    ) -> None:
        self.session = session
        self.project_repository = project_repository
        self.document_repository = document_repository
        self.storage_provider = storage_provider
        self.document_content_repository = document_content_repository
        self.chunk_service = chunk_service

        self.pdf_extractor = PDFExtractor()
        self.text_normalizer = TextNormalizer()

    async def upload(
        self,
        project_id: UUID,
        file: UploadFile
    ) -> Document:

        project = self.project_repository.get_by_id(project_id)

        if project is None:
            raise ProjectNotFoundException()

        content: bytes = await file.read()
        document_id = uuid4()

        extension = (
            Path(file.filename or "").suffix
        )

        stored_file_name = f"{document_id}{extension}"
        file_path = (
            self.storage_provider.save(
                project_id=project_id,
                filename=stored_file_name,
                content=content
            )
        )

        document = Document(
            id=document_id,
            project_id=project_id,
            file_path=file_path,
            original_file_name=file.filename or stored_file_name,
            stored_file_name=stored_file_name,
            mime_type=file.content_type or "application/octet-stream",
            file_size=len(content),
            status=DocumentStatus.UPLOADED
        )

        self.document_repository.add(document)
        self.session.commit()
        self.session.refresh(document)

        extracted_text = self.pdf_extractor.extract(
            document.file_path
        )

        normalized_text  = self.text_normalizer.normalize(
            extracted_text
        )

        content_record = DocumentContent(
            document_id=document.id,
            raw_content=extracted_text,
            normalized_content=normalized_text
        )

        self.document_content_repository.add(content_record)

        self.chunk_service.generate_chunk(
            document_id=document_id,
            text=normalized_text
        )

        document.status = DocumentStatus.PROCESSED

        self.session.commit()
        self.session.refresh(document)

        return document

    def get(
        self,
        document_id: UUID,
    ) -> Document:

        document = (
            self.document_repository.get_by_id(
                document_id
            )
        )

        if document is None:
            raise DocumentNotFoundException()

        return document

    def get_by_project(
        self,
        project_id: UUID,
    ) -> list:

        return (
            self.document_repository.get_by_project_id(
                project_id
            )
        )

    def delete(
        self,
        document_id: UUID,
    ) -> None:

        document = self.get(document_id)

        self.storage_provider.delete(
            document.file_path
        )

        self.document_repository.delete(document)
        self.session.commit()