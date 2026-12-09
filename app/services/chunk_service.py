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

from app.document_processing.chunkers.base import (
    BaseChunker,
)

class ChunkService:

    def __init__(
        self,
        document_chunk_repository: DocumentChunkRepository,
        chunker: BaseChunker
    ) -> None:
        self.document_chunk_repository = (
            document_chunk_repository
        )

        self.chunker = chunker

    def generate_chunk(
        self,
        document_id:UUID,
        text: str
    ) -> list:
        chunk_data_list = self.chunker.split(text)

        entities: list[DocumentChunk] = []

        for index, chunk_data in enumerate(chunk_data_list):

            entity = DocumentChunk(
                        document_id=document_id,
                        chunk_index=index,
                        chunk_strategy=ChunkStrategy.RECURSIVE,
                        content=chunk_data.content,
                        start_char=chunk_data.start_char,
                        end_char=chunk_data.end_char,
                        page_number=chunk_data.page_number
                    )
            
            self.document_chunk_repository.add(entity)
            entities.append(entity)

        return entities
