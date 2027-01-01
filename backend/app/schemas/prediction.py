from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class TopKItem(BaseModel):
    label: str
    confidence: float


class PredictionResponse(BaseModel):
    predicted_label: str
    confidence: float
    margin: float
    entropy: float
    top_k: list[TopKItem]
    latency_ms: float
    true_label: str | None = None
    sample_id: str | None = None


class FrameRequest(BaseModel):
    image_base64: str
    roi_crop: bool = True
    roi_ratio: float = Field(default=0.76, ge=0.4, le=1.0)


class HealthResponse(BaseModel):
    status: str
    model: str
    num_classes: int
    provider: str
    warmup_latency_ms: float
    uptime_seconds: float


class VideoTimelineItem(BaseModel):
    time_sec: float
    label: str
    confidence: float
    latency_ms: float


class VideoAnalysisResponse(BaseModel):
    frames_analyzed: int
    duration_sec: float
    avg_latency_ms: float
    transcript: str
    timeline: list[VideoTimelineItem]


class MetadataResponse(BaseModel):
    metadata: dict[str, Any]
    policy: dict[str, Any]
    samples: list[dict[str, Any]]
    leakage_audit: dict[str, Any]
