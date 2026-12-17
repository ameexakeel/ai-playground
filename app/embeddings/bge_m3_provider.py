import ollama

from app.embeddings.provider import EmbeddingProvider

class BgeM3Provider(EmbeddingProvider):

    @property
    def MODEL(self) -> str:
        return "bge-m3"

    @property
    def DIMENSION(self) -> int:
        return 1024

    def embed(
        self,
        texts: list[str]
    ) -> list[list[float]]:

        response = ollama.embed(
            model=self.MODEL,
            input=texts
        )

        return response["embeddings"]