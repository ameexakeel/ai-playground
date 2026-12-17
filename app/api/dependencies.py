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

from app.document_processing.chunkers.recursive_chunker import (
    RecursiveChunker,
)

from app.services.chunk_service import (
    ChunkService,
)

from app.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)

from app.embeddings.bge_m3_provider import (
    BgeM3Provider,
)

from app.repositories.chunk_embedding_repository import (
    ChunkEmbeddingRepository,
)

from app.services.embedding_service import (
    EmbeddingService,
)

from app.repositories.embedding_job_repository import (
    EmbeddingJobRepository,
)

from app.services.embedding_job_service import (
    EmbeddingJobService,
)

from app.services.retrieval_service import RetrievalService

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

def get_chunker() -> RecursiveChunker:
    return RecursiveChunker()

def get_document_chunk_repository(
    db: Session = Depends(get_db)
) -> DocumentChunkRepository:
    return DocumentChunkRepository(session=db)

def get_chunk_service(
    repository: DocumentChunkRepository = Depends(get_document_chunk_repository),
    chunker: RecursiveChunker = Depends(get_chunker)
) -> ChunkService:
    return ChunkService(repository, chunker)

def get_project_service(
    db: Session =Depends(get_db),
    project_repositort: ProjectRepository = Depends(get_project_repository),
    document_repository: DocumentRepository = Depends(get_document_repository),
    storage_provider: LocalStorageProvider = Depends(get_storage_provider)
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
    chunk_service: ChunkService = Depends(get_chunk_service)
) -> DocumentService:
    return DocumentService(
        session=db,
        project_repository=project_repository,
        document_repository=document_repository,
        document_content_repository=document_content_repository,
        storage_provider=storage_provider,
        chunk_service=chunk_service
    )

def get_chunk_embedding_repository(
    db: Session = Depends(get_db),
) -> ChunkEmbeddingRepository:
    return ChunkEmbeddingRepository(
        session=db,
    )

def get_embedding_provider() -> BgeM3Provider:
    return BgeM3Provider()

def get_embedding_repository(
    db: Session = Depends(get_db)
) -> ChunkEmbeddingRepository:
    return ChunkEmbeddingRepository(db)

def get_embedding_service(
    db: Session = Depends(get_db),
    document_chunk_repository: DocumentChunkRepository = Depends(get_document_chunk_repository),
    chunk_embedding_repository: ChunkEmbeddingRepository = Depends(get_embedding_repository),
    provider: BgeM3Provider = Depends(get_embedding_provider)
) -> EmbeddingService:
    return EmbeddingService(
        db,
        document_chunk_repository,
        chunk_embedding_repository,
        provider
    )

def get_embedding_job_repository(
    db: Session = Depends(get_db),
) -> EmbeddingJobRepository:
    return EmbeddingJobRepository(session=db)

def get_embedding_job_service(
    db: Session = Depends(get_db),
    embedding_job_repository: EmbeddingJobRepository = Depends(get_embedding_job_repository),
    document_repository: DocumentRepository = Depends(get_document_repository),
    document_chunk_repository: DocumentChunkRepository = Depends(get_document_chunk_repository),
    provider: BgeM3Provider = Depends(get_embedding_provider),
) -> EmbeddingJobService:
    return EmbeddingJobService(
        session=db,
        embedding_job_repository=embedding_job_repository,
        document_repository=document_repository,
        document_chunk_repository=document_chunk_repository,
        embedding_model=provider.MODEL,
    )

def get_retrieval_service(
    embedding_repository: ChunkEmbeddingRepository = Depends(
        get_chunk_embedding_repository,
    ),
    embedding_provider: BgeM3Provider = Depends(
        get_embedding_provider,
    ),
) -> RetrievalService:
    return RetrievalService(
        embedding_repository=embedding_repository,
        embedding_provider=embedding_provider,
    )