from __future__ import annotations

from typing import Any
from fastapi import APIRouter

from backend.app.schemas.prediction import MetadataResponse
from backend.app.services.report_service import build_metadata_payload, build_reports_payload

router = APIRouter(tags=["reports"])


@router.get("/api/metadata", response_model=MetadataResponse)
def get_metadata() -> MetadataResponse:
    return MetadataResponse(**build_metadata_payload())


@router.get("/api/reports")
def get_reports() -> dict[str, Any]:
    return build_reports_payload()
