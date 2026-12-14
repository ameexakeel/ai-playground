from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.chunk_embedding import (
    ChunkEmbedding,
)
from app.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)

from app.repositories.chunk_embedding_repository import (
    ChunkEmbeddingRepository,
)

from app.embeddings.provider import (
    EmbeddingProvider,
)

class EmbeddingService:
    def __init__(
        self,
        session: Session,
        document_chunk_repository: DocumentChunkRepository,
        chunk_embedding_repository:ChunkEmbeddingRepository,
        embedding_provider: EmbeddingProvider
    ) -> None:
        self.session = session
        self.document_chunk_repository = document_chunk_repository
        self.embedding_repository = chunk_embedding_repository
        self.embedding_provider = embedding_provider
        self.embedding_model = embedding_provider.MODEL

    def generate_document_embeddings(
        self,
        document_id: UUID
    ) -> list[ChunkEmbedding]:

        chunks = (
            self.document_chunk_repository
            .get_by_document_id(
                document_id,
            )
        )

        if not chunks:
          return []

        texts = [chunk.content for chunk in chunks]

        vectors = self.embedding_provider.embed(texts)

        entities: list[ChunkEmbedding] = []

        for chunk, vector in zip(chunks, vectors):
            entity = ChunkEmbedding(
                chunk_id=chunk.id,
                embedding_model=self.embedding_model,
                dimensions=len(vector),
                embedding=vector
            )

            self.embedding_repository.add(entity=entity)
            entities.append(entity)

        self.session.commit()

        return entities