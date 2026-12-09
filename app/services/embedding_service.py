from app.db.models.chunk_embedding import (
    ChunkEmbedding,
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
        embedding_repository:ChunkEmbeddingRepository,
        embedding_provider: EmbeddingProvider
    ) -> None:
        self.embedding_repository = embedding_repository
        self.embedding_provider = embedding_provider
        self.embedding_model = embedding_provider.MODEL

    def generate_emdbeddings(
        self,
        chunks
    ) -> list[ChunkEmbedding]:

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

        return entities