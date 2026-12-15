from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

import app.db.models  # noqa: F401 -- registers all models on Base.metadata
from app.core.config import get_settings
from app.db.base import Base
from app.db.enums.chunk_strategy import ChunkStrategy
from app.db.enums.document_status import DocumentStatus
from app.db.models.document import Document
from app.db.models.document_chunk import DocumentChunk
from app.db.models.project import Project

# Tests run against a dedicated PostgreSQL database (same server/credentials
# as dev, name "<postgres_db>_test") so the worker's own `SessionLocal()`
# calls and the test setup see the same, real, committed data -- no
# savepoint/rollback tricks needed. Create it once with e.g.
#   createdb <postgres_db>_test
# (or `CREATE DATABASE "<postgres_db>_test";` via psql).

_settings = get_settings()

TEST_DATABASE_URL = URL.create(
    "postgresql+psycopg",
    username=_settings.postgres_user,
    password=_settings.postgres_password.get_secret_value(),
    host=_settings.postgres_host,
    port=_settings.postgres_port,
    database=f"{_settings.postgres_db}_test",
).render_as_string(hide_password=False)

test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestSessionLocal = sessionmaker(bind=test_engine, autoflush=True, autocommit=False)

TABLES_IN_FK_ORDER = (
    "embedding_jobs",
    "chunk_embeddings",
    "document_chunks",
    "document_contents",
    "documents",
    "projects",
)

@pytest.fixture(scope="session", autouse=True)
def _test_schema():
    Base.metadata.create_all(bind=test_engine)
    yield

@pytest.fixture(autouse=True)
def _truncate_tables():
    yield
    with test_engine.begin() as connection:
        connection.execute(
            text(f"TRUNCATE TABLE {', '.join(TABLES_IN_FK_ORDER)} RESTART IDENTITY CASCADE")
        )

@pytest.fixture
def db_session() -> Session:
    session = TestSessionLocal()
    yield session
    session.close()

@pytest.fixture(autouse=True)
def mock_embedding_provider(monkeypatch):
    def fake_embed(self, texts: list[str]) -> list[list[float]]:
        return [[0.1] * 8 for _ in texts]

    monkeypatch.setattr(
        "app.embeddings.bge_m3_provider.BgeM3Provider.embed",
        fake_embed,
    )

@pytest.fixture
def client(db_session) -> TestClient:
    from app.api.dependencies import get_db
    from app.main import app

    def _get_db_override():
        yield db_session

    app.dependency_overrides[get_db] = _get_db_override

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

@pytest.fixture
def project(db_session: Session) -> Project:
    entity = Project(name=f"test-project-{uuid4()}")
    db_session.add(entity)
    db_session.commit()
    db_session.refresh(entity)
    return entity

@pytest.fixture
def document(db_session: Session, project: Project) -> Document:
    entity = Document(
        project_id=project.id,
        original_file_name="test.pdf",
        stored_file_name=f"{uuid4()}.pdf",
        file_path="storage/uploads/test.pdf",
        mime_type="application/pdf",
        file_size=1024,
        status=DocumentStatus.PROCESSED,
    )
    db_session.add(entity)
    db_session.commit()
    db_session.refresh(entity)
    return entity

def make_chunks(db_session: Session, document: Document, count: int) -> list[DocumentChunk]:
    chunks = []

    for index in range(count):
        chunk = DocumentChunk(
            document_id=document.id,
            chunk_strategy=ChunkStrategy.RECURSIVE,
            chunk_index=index,
            start_char=index * 100,
            end_char=(index + 1) * 100,
            content=f"chunk content {index}",
            token_count=10,
        )
        db_session.add(chunk)
        chunks.append(chunk)

    db_session.commit()

    for chunk in chunks:
        db_session.refresh(chunk)

    return chunks
