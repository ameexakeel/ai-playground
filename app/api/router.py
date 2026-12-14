from fastapi import APIRouter

from app.api.v1.health import router as health
from app.api.v1.projects import router as projects
from app.api.v1.documents import router as documents
from app.api.v1.embeddings import router as embeddings

router = APIRouter()

router.include_router(health)

router.include_router(
    projects,
    prefix="/api/v1"
)
router.include_router(
    documents,
    prefix="/api/v1",
)

router.include_router(
    embeddings,
    prefix="/api/v1",
)