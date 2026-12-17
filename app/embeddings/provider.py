from abc import ABC, abstractmethod

class EmbeddingProvider(ABC):

    @property
    @abstractmethod
    def MODEL(self) -> str:
        ...

    @property
    @abstractmethod
    def DIMENSION(self) -> int:
        ...

    @abstractmethod
    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        raise NotImplementedError