from abc import ABC
from abc import abstractmethod
from app.document_processing.chunkers.models import (
    ChunkData,
)

class BaseChunker(ABC):

    @abstractmethod
    def split(
        self,
        text: str,
    ) -> list[ChunkData]:
        raise NotImplementedError