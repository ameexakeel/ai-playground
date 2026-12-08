from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.document_processing.chunkers.base import BaseChunker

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
    ) -> list:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len
        )

        return splitter.split_text(text)