from uuid import UUID

from app.db.enums.chunk_strategy import (
    ChunkStrategy,
)
from app.db.models.document_chunk import (
    DocumentChunk,
)
from app.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)
from app.document_processing.chunkers.recursive_chunker import (
    RecursiveChunker,
)

class ChunkService:

    def __init__(
        self,
        document_chunk_repository: DocumentChunkRepository
    ) -> None:
        self.document_chunk_repository = (
            document_chunk_repository
        )

        self.chunker = RecursiveChunker()

    def generate_chunk(
        self,
        document_id:UUID,
        text: str
    ) -> list:
        chunks = self.chunker.split(text)

        entities: list[DocumentChunk] = []
        search_start = 0

        for index, chunk in enumerate(chunks):
            start_char = text.find(
                chunk,
                search_start
            )

            if start_char == -1:
                start_char = search_start

            end_char = start_char + len(chunk)

            search_start = start_char + 1

            entities.append(
                DocumentChunk(
                    document_id=document_id,
                    chunk_index=index,
                    chunk_strategy=ChunkStrategy.RECURSIVE,
                    content=chunk,
                    start_char=start_char,
                    end_char=end_char,
                    page_number=None
                )
            )

        for entity in entities:
            self.document_chunk_repository.add(entity)

        return entities
