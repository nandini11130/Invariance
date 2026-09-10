"""Invariant — OMS<->WMS Governance & Remediation Tower (FastAPI skeleton)."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from scenarios import SCENARIOS

app = FastAPI(title="Invariant — Governance & Remediation Tower")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/scenarios")
async def list_scenarios():
    return SCENARIOS
