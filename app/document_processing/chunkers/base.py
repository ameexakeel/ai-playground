from abc import ABC
from abc import abstractmethod

class BaseChunker(ABC):

    @abstractmethod
    def split(
        self,
        text: str,
    ) -> list:
        raise NotImplementedError