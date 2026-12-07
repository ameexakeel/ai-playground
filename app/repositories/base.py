from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base as BaseDB

ModelType = TypeVar("ModelType", bound=BaseDB)

class BaseRepository(Generic[ModelType]):
    def __init__(
            self, 
            session: Session, 
            model: type[ModelType]
        ):
        self.session = session
        self.model = model

    def add(self, entity: ModelType) -> None:
        self.session.add(entity)

    def get_by_id(self, entity_id: UUID) -> ModelType | None:
        return self.session.get(self.model, entity_id)

    def get_all(self) -> list[ModelType]:
        return list(
            self.session.scalars(select(self.model)).all()
        )

    def delete(self, entity: ModelType) -> None:
        self.session.delete(entity)