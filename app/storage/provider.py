from uuid import UUID
from abc import ABC, abstractmethod
from pathlib import Path

class StorageProvider(ABC):

    @abstractmethod
    def save(
        self,
        *,
        project_id: UUID,
        filename: str,
        content,
    ) -> str:
        """
        Returns stored file path
        """
        raise NotImplementedError

    @abstractmethod
    def delete(
        self,
        file_path
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def exists(
        self,
        file_path: str,
    ) -> bool:
        raise NotImplementedError