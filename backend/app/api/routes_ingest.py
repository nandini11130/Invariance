"""Health check + demo NACK ingestion triggers (canned scenarios)."""
from fastapi import APIRouter

from app.data.scenarios import SCENARIOS

router = APIRouter(prefix="/api", tags=["ingest"])


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/scenarios")
async def list_scenarios():
    return SCENARIOS
