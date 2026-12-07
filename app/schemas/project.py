from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema

class ProjectCreate(BaseSchema):
    name: str = Field(
        min_length=3,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=1000
    )

class ProjectResponse(BaseSchema):
    id: UUID

    name: str

    description: str | None

    created_at: datetime

    updated_at: datetime | None