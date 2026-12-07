from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.dependencies import get_project_service
from app.schemas.response import ApiResponse
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.project_service import ProjectService

router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)

@router.get(
    "",
    response_model=ApiResponse[list[ProjectResponse]]
)
def get_projects(
    service: ProjectService = Depends(get_project_service)
):
    projects = service.get_all()

    return ApiResponse(
        data=[
            ProjectResponse.model_validate(project) for project in projects
        ]
    )

@router.post(
    "",
    response_model=ApiResponse[ProjectResponse]
)
def create_project(payload: ProjectCreate, service: ProjectService = Depends(get_project_service)):
    project = service.create(payload)
    return ApiResponse(
        data=[
            ProjectResponse.model_validate(project)
        ]
    )

@router.get(
    "/{entity_id}",
    response_model=ApiResponse[ProjectResponse]
)
def get_project(entity_id: UUID, service: ProjectService = Depends(get_project_service)):
    project = service.get(entity_id)
    return ApiResponse(
        data=[
            ProjectResponse.model_validate(project)
        ]
    )

@router.delete(
    "/{entity_id}",
    response_model=ApiResponse[None]
)
def delete_project(entity_id: UUID, service: ProjectService = Depends(get_project_service)):
    service.delete(entity_id)
    return ApiResponse(data=None)