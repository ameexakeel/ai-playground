from datetime import datetime
from uuid import UUID

from app.db.enums.document_status import DocumentStatus
from app.schemas.base import BaseSchema

class DocumentResponse(
    BaseSchema
):
    id: UUID

    project_id: UUID

    original_file_name: str

    stored_file_name: str

    file_path: str

    mime_type: str

    file_size: int

    status: DocumentStatus

    created_at: datetime

    updated_at: datetime | None