from abc import ABC, abstractmethod
from typing import ClassVar

class EmbeddingProvider(ABC):

    @property
    @abstractmethod
    def MODEL(self) -> str:
        ...

    @abstractmethod
    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        raise NotImplementedError