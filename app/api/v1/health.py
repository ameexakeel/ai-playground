from urllib.parse import urlencode
from fastapi import APIRouter, status
from fastapi.responses import RedirectResponse

router = APIRouter()

@router.get(
    "/",
    tags=["Health"]
)
def index():
    param = urlencode({"message": "redirected from base"})
    return RedirectResponse(f"/docs?{param}", status.HTTP_307_TEMPORARY_REDIRECT)
    """
    return {
        "message": "Check the below routes for more details",
        "routes": ["/docs", "/health"]
    }
    """

@router.get(
    "/health",
    tags=["Health"]
)
def health():
    return {
        "status": "healthy"
    }