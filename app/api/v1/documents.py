from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from fastapi import File
from fastapi import UploadFile

from app.api.dependencies import (
    get_document_service,
)

from app.schemas.document import (
    DocumentResponse,
)

from app.schemas.response import (
    ApiResponse,
)

from app.services.document_service import (
    DocumentService,
)


router = APIRouter(
    tags=["Documents"],
)

@router.post(
    "/projects/{project_id}/documents",
    response_model=ApiResponse[DocumentResponse],
)
async def upload_document(
    project_id: UUID,
    file: UploadFile = File(...),
    service: DocumentService = Depends(
        get_document_service,
    ),
):
    document = await service.upload(
        project_id=project_id,
        file=file,
    )

    return ApiResponse(
        data=DocumentResponse.model_validate(
            document,
        )
    )

@router.get(
    "/documents/{document_id}",
    response_model=ApiResponse[DocumentResponse],
)
def get_document(
    document_id: UUID,
    service: DocumentService = Depends(
        get_document_service,
    ),
):
    document = service.get(
        document_id,
    )

    return ApiResponse(
        data=DocumentResponse.model_validate(
            document,
        )
    )

@router.get(
    "/projects/{project_id}/documents",
    response_model=ApiResponse[
        list[DocumentResponse]
    ],
)
def get_project_documents(
    project_id: UUID,
    service: DocumentService = Depends(
        get_document_service,
    ),
):
    documents = service.get_by_project(
        project_id,
    )

    return ApiResponse(
        data=[
            DocumentResponse.model_validate(
                document,
            )
            for document in documents
        ]
    )

@router.delete(
    "/documents/{document_id}",
    response_model=ApiResponse[None],
)
def delete_document(
    document_id: UUID,
    service: DocumentService = Depends(
        get_document_service,
    ),
):
    service.delete(
        document_id,
    )

    return ApiResponse(
        data=None,
    )