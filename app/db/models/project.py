from uuid import UUID, uuid4

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.db.base import Base
from app.db.mixins.timestamp import TimestampMixin

class Project(TimestampMixin, Base):
    __tablename__ = "projects"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )

    name: Mapped[str] = mapped_column(String(100), index=True)
    
    description: Mapped[str|None] = mapped_column(Text, nullable=True)

    documents = relationship(
        "Document",
        back_populates="project",
        cascade="all, delete-orphan"
    )