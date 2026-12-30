import secrets
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException

from app.config import settings
from app.rag.ingestion import ingest

router = APIRouter()


@router.post("/ingest")
def run_ingest(x_admin_token: Annotated[str, Header()] = "") -> dict[str, int]:
    if not settings.admin_token or not secrets.compare_digest(
        x_admin_token.encode(), settings.admin_token.encode()
    ):
        raise HTTPException(status_code=403, detail="A valid admin token is required")
    return ingest()
