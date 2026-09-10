"""Invariant — OMS<->WMS Governance & Remediation Tower.

Pipeline: NACK ingestion -> catalog-grounded patch proposal -> deterministic
risk scoring -> pre-flight schema dry-run -> zero-touch auto-replay (GREEN)
or dual-key maker-checker quarantine (AMBER/RED) -> SHA-256 audit ledger.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import routes_audit, routes_ingest, routes_maker_checker, routes_patch, routes_replay, routes_risk
from app.config import CORS_ORIGINS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(title="Invariant — Governance & Remediation Tower")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_ingest.router)
app.include_router(routes_patch.router)
app.include_router(routes_risk.router)
app.include_router(routes_replay.router)
app.include_router(routes_maker_checker.router)
app.include_router(routes_audit.router)
