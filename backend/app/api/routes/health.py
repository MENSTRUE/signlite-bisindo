from __future__ import annotations

import time
from fastapi import APIRouter

from backend.app.schemas.prediction import HealthResponse
from backend.app.services.prediction_service import CLASSES, METADATA, START_TIME, get_engine

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    eng = get_engine()
    return HealthResponse(
        status="ok",
        model=str(METADATA.get("champion_model", "mobilenet_v3_small")),
        num_classes=len(CLASSES),
        provider="CPUExecutionProvider",
        warmup_latency_ms=eng.warmup_latency_ms,
        uptime_seconds=round(time.time() - START_TIME, 1),
    )
