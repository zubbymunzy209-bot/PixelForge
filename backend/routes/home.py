from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()


@router.get("/")
async def get_status():
    return HTMLResponse(
        content="<h3>PixelForge backend is running. Open the PixelForge frontend to use it.</h3>"
    )


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness probe for Railway. Reveals no configuration."""
    return {"status": "ok"}
