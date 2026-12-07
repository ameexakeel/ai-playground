from fastapi import status
from app.exceptions.base import AppException

class ProjectNotFoundException(AppException):

    def __init__(self, 
        message: str = "Project not found"
    ) -> None:
        super().__init__(message, status.HTTP_404_NOT_FOUND)
