from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter()


@router.get("/")
def page():
    return FileResponse(Path(__file__).parent / "static" / "index.html", media_type="text/html")
