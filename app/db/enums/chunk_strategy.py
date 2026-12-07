from enum import StrEnum

class ChunkStrategy(StrEnum):
    RECURSIVE = "RECURSIVE"
    TOKEN = "TOKEN"
    SEMANTIC = "SEMANTIC"