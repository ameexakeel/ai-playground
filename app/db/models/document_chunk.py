from uuid import UUID
from uuid import uuid4

from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import Text
from sqlalchemy import Enum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.db.mixins.timestamp import (
    TimestampMixin,
)
from app.db.enums.chunk_strategy import (
    ChunkStrategy,
)

class DocumentChunk(
    TimestampMixin,
    Base,
):
    __tablename__ = "document_chunks"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    document_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey(
            "documents.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    chunk_strategy: Mapped[ChunkStrategy] = (
        mapped_column(
            Enum(
                ChunkStrategy,
                name="chunk_strategy",
            ),
            nullable=False,
        )
    )

    start_char: Mapped[int] = mapped_column(
        nullable=False,
    )

    end_char: Mapped[int] = mapped_column(
        nullable=False,
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    page_number: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    token_count: Mapped[int] = mapped_column(
        nullable=True,
    )

    document = relationship(
        "Document",
        back_populates="chunks",
    )

    embeddings = relationship(
        "ChunkEmbedding",
        back_populates="chunk",
        cascade="all, delete-orphan",
    )