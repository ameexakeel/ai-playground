from app.embeddings.provider import EmbeddingProvider

from app.repositories.chunk_embedding_repository import (
    ChunkEmbeddingRepository,
)

from app.schemas.retrieval import (
    RetrievalRequest,
    RetrievalResponse,
    RetrievalResult,
)

class RetrievalService:

    def __init__(
        self,
        embedding_repository: ChunkEmbeddingRepository,
        embedding_provider: EmbeddingProvider
    ) -> None:
        self.embedding_repository = embedding_repository
        self.embedding_provider = embedding_provider

    def search(
        self,
        request: RetrievalRequest
    ) -> RetrievalResponse:

        embedding_model = self.embedding_provider.MODEL
        embedding_dimension = self.embedding_provider.DIMENSION

        vectors = self.embedding_provider.embed([request.query])

        if len(vectors) != 1:
            raise ValueError("Embedding provider must return exactly one vector.")

        query_vector = vectors[0]

        if len(query_vector) != embedding_dimension:
            raise ValueError(f"{embedding_model} must return a {embedding_dimension}-dimensional vector.")

        matches = self.embedding_repository.search_similar(
            query_vector=query_vector,
            embedding_model=embedding_model,
            top_k=request.top_k,
            project_id=request.project_id,
            document_id=request.document_id
        )

        results = [
            RetrievalResult(
                chunk_id=chunk.id,
                document_id=chunk.document_id,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                page_number=chunk.page_number,
                similarity_score=score
            )

            for chunk, score in matches
        ]

        return RetrievalResponse(
            query=request.query,
            results=results,
            embedding_model=embedding_model
        )