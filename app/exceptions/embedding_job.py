from fastapi import status

from app.exceptions.base import AppException

class EmbeddingJobNotFoundException(AppException):

    def __init__(
        self,
        message: str = "Embedding job not found"
    ) -> None:
        super().__init__(message, status.HTTP_404_NOT_FOUND)

class EmbeddingJobNotRetryableException(AppException):

    def __init__(
        self,
        message: str = "Embedding job is not eligible for retry"
    ) -> None:
        super().__init__(message, status.HTTP_409_CONFLICT)
