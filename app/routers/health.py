"""Health endpoints: process liveness and database readiness."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.deps import get_db
from app.schemas import HealthStatus

router = APIRouter(tags=["health"])


@router.get("/health/live", response_model=HealthStatus)
def liveness() -> HealthStatus:
    """Process liveness — no dependency checks."""
    return HealthStatus(status="ok")


@router.get("/health/ready", response_model=HealthStatus)
def readiness(db: Annotated[Session, Depends(get_db)]) -> HealthStatus:
    """Database readiness — runs a trivial query against the engine."""
    db.execute(text("SELECT 1"))
    return HealthStatus(status="ready")
