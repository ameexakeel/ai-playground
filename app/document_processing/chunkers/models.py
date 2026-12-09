from dataclasses import dataclass

@dataclass(slots=True)
class ChunkData:
    content: str
    start_char: int
    end_char: int
    page_number: int | None = None #TODO: Implement page-aware extraction before citation module.