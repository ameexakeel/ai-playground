from fastapi import status

from app.exceptions.base import AppException

class DocumentNotFoundException(
    AppException
):
    def __init__(self) -> None:
        super().__init__(
            message="Document not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )