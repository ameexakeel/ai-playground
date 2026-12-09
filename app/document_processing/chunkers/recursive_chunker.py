from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.document_processing.chunkers.base import BaseChunker
from app.document_processing.chunkers.models import (
    ChunkData,
)

class RecursiveChunker(BaseChunker):

    def __init__(
        self,
        chunk_size: int =1000,
        chunk_overlap: int = 200
    ) -> None:
        self.chunk_overlap = chunk_overlap
        self.chunk_size = chunk_size
        
    def split(
        self,
        text: str
    ) -> list[ChunkData]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len
        )

        chunks = splitter.split_text(text)
        result: list[ChunkData] = []
        search_start = 0

        for chunk in (chunks):
            start_char = text.find(
                chunk,
                search_start
            )

            if start_char == -1:
                start_char = search_start

            end_char = start_char + len(chunk)

            search_start = start_char + 1

            result.append(
                ChunkData(
                    content=chunk,
                    start_char=start_char,
                    end_char=end_char
                )
            )

        return result