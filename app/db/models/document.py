from uuid import UUID, uuid4

from sqlalchemy import BigInteger, String, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.db.base import Base
from app.db.enums.document_status import DocumentStatus
from app.db.mixins.timestamp import TimestampMixin

class Document(TimestampMixin, Base):
    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey(
            "projects.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    original_file_name: Mapped[str] = mapped_column(
        String(250),
        nullable=False
    )

    stored_file_name: Mapped[str] = mapped_column(
        String(250),
        nullable=False
    )

    file_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    mime_type: Mapped[str] = mapped_column(
        String(70),
        nullable=False
    )

    file_size: Mapped[str] = mapped_column(
        BigInteger,
        nullable=False
    )

    status: Mapped[DocumentStatus] = mapped_column(
        Enum(
            DocumentStatus,
            name="document_status"
        ),
        nullable=False,
        default=DocumentStatus.UPLOADED
    )

    project = relationship(
        "Project",
        back_populates="documents"
    )

    content_record = relationship(
        "DocumentContent",
        back_populates="document",
        cascade="all, delete-orphan",
        uselist=False,
    )

    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan",
    )