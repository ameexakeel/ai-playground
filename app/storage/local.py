from uuid import UUID
from pathlib import Path
from app.storage.provider import StorageProvider

class LocalStorageProvider(StorageProvider):

    def __init__(self, root_directory: Path) -> None:
        self.root_directory = root_directory

    def save(
        self,
        *,
        project_id:UUID,
        filename: str,
        content: bytes
    ) -> str:
        
        project_directory  = (
            self.root_directory / str(project_id)
        )

        project_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = (
            project_directory / filename
        )

        file_path.write_bytes(content)

        return str(file_path)

    def delete(
        self,
        file_path: str
    ) -> None:
        path = Path(file_path)

        if path.exists():
            path.unlink()

    def exists(
        self,
        file_path: str
    ) -> bool:
        
        return Path(file_path).exists()
