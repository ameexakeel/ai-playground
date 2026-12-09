import ollama

from app.embeddings.provider import EmbeddingProvider

class BgeM3Provider(EmbeddingProvider):

    @property
    def MODEL(self) -> str:
        return "bge-m3"

    def embed(
        self,
        texts: list[str]
    ) -> list[list[float]]:

        response = ollama.embed(
            model=self.MODEL,
            input=texts
        )

        return response["embeddings"]