from __future__ import annotations

import base64
import io
import json
import tempfile
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import cv2
from fastapi import FastAPI, File, HTTPException, Query, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image

from backend.config import (
    META_PATH,
    ONNX_PATH,
    PLOTS_DIR,
    POLICY_PATH,
    REPORTS_DIR,
    ROOT_DIR,
    SAMPLES_DIR,
    SAMPLES_JSON,
    load_all_reports,
    load_json,
)
from backend.engine import SignLiteEngine, TemporalSmoother
from backend.schemas import (
    FrameRequest,
    HealthResponse,
    MetadataResponse,
    PredictionResponse,
    VideoAnalysisResponse,
)

START_TIME = time.time()
METADATA = load_json(META_PATH, {})
POLICY = load_json(POLICY_PATH, {})
SAMPLE_SIGNS = load_json(SAMPLES_JSON, [])
CLASSES: list[str] = METADATA.get("classes") or POLICY.get("classes") or list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
IMG_SIZE = int(POLICY.get("preprocessing", {}).get("img_size", 224))

ENGINE: SignLiteEngine | None = None


def get_engine() -> SignLiteEngine:
    global ENGINE
    if ENGINE is None:
        ENGINE = SignLiteEngine(
            onnx_path=ONNX_PATH,
            classes=CLASSES,
            img_size=IMG_SIZE,
            mean=METADATA.get("imagenet_mean"),
            std=METADATA.get("imagenet_std"),
        )
    return ENGINE


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_engine()
    yield


app = FastAPI(
    title="SignLite BISINDO Studio API",
    description="Real-time 26-class Indonesian Sign Language (BISINDO) ONNX Runtime CPU service.",
    version="2.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if SAMPLES_DIR.exists():
    app.mount("/samples", StaticFiles(directory=str(SAMPLES_DIR)), name="samples")
if PLOTS_DIR.exists():
    app.mount("/plots", StaticFiles(directory=str(PLOTS_DIR)), name="plots")


@app.get("/api/health", response_model=HealthResponse)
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


@app.get("/api/metadata", response_model=MetadataResponse)
def get_metadata() -> MetadataResponse:
    samples_out = [{**s, "image_url": f"/samples/{Path(s['image_file']).name}"} for s in SAMPLE_SIGNS]
    return MetadataResponse(
        metadata=METADATA,
        policy=POLICY,
        samples=samples_out,
        leakage_audit=load_json(REPORTS_DIR / "leakage_audit.json", {}),
    )


@app.get("/api/reports")
def get_reports() -> dict[str, Any]:
    return load_all_reports()


@app.post("/api/predict/image", response_model=PredictionResponse)
async def predict_image(
    file: UploadFile = File(...),
    roi_crop: bool = Query(default=False),
    roi_ratio: float = Query(default=0.76, ge=0.4, le=1.0),
) -> PredictionResponse:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    try:
        with Image.open(io.BytesIO(raw)) as im:
            res = get_engine().predict_pil(im, roi_crop=roi_crop, roi_ratio=roi_ratio)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {exc}") from exc
    return PredictionResponse(**res)


@app.post("/api/predict/frame", response_model=PredictionResponse)
def predict_frame(req: FrameRequest) -> PredictionResponse:
    b64 = req.image_base64.split(",", 1)[-1]
    try:
        raw = base64.b64decode(b64)
        with Image.open(io.BytesIO(raw)) as im:
            res = get_engine().predict_pil(im, roi_crop=req.roi_crop, roi_ratio=req.roi_ratio)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid base64 frame: {exc}") from exc
    return PredictionResponse(**res)


@app.get("/api/predict/sample/{sample_id}", response_model=PredictionResponse)
def predict_sample(sample_id: str) -> PredictionResponse:
    match = next((s for s in SAMPLE_SIGNS if s["id"] == sample_id), None)
    if match is None:
        raise HTTPException(status_code=404, detail=f"Sample {sample_id} not found.")
    img_path = ROOT_DIR / match["image_file"]
    if not img_path.exists():
        raise HTTPException(status_code=404, detail="Sample image file missing on disk.")
    with Image.open(img_path) as im:
        res = get_engine().predict_pil(im, roi_crop=False)
    res["true_label"] = match["true_label"]
    res["sample_id"] = sample_id
    return PredictionResponse(**res)


@app.post("/api/predict/video", response_model=VideoAnalysisResponse)
async def predict_video(
    file: UploadFile = File(...),
    sample_fps: float = Query(default=3.0, ge=0.5, le=10.0),
    conf_floor: float = Query(default=0.65, ge=0.2, le=0.98),
) -> VideoAnalysisResponse:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded video file is empty.")
    suffix = Path(file.filename or "clip.mp4").suffix or ".mp4"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(raw)
        tmp_path = Path(tmp.name)

    eng = get_engine()
    smoother = TemporalSmoother(window_frames=5, min_votes=3, conf_floor=conf_floor, cooldown_ms=900)
    timeline: list[dict[str, Any]] = []
    transcript_chars: list[str] = []
    duration_sec = 0.0

    try:
        cap = cv2.VideoCapture(str(tmp_path))
        if not cap.isOpened():
            raise HTTPException(status_code=400, detail="Unable to decode uploaded video.")
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration_sec = round(total_frames / max(fps, 1.0), 2) if total_frames > 0 else 0.0
        step = max(1, int(round(fps / sample_fps)))
        frame_idx = 0

        while len(timeline) < 150:
            ok, frame_bgr = cap.read()
            if not ok:
                break
            if frame_idx % step == 0:
                t_sec = round(frame_idx / max(fps, 1.0), 2)
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                pred = eng.predict_pil(Image.fromarray(rgb), roi_crop=False)
                timeline.append({
                    "time_sec": t_sec,
                    "label": pred["predicted_label"],
                    "confidence": pred["confidence"],
                    "latency_ms": pred["latency_ms"],
                })
                sm = smoother.push(pred["predicted_label"], pred["confidence"], now_ms=t_sec * 1000.0)
                if sm["locked_letter"]:
                    transcript_chars.append(sm["locked_letter"])
            frame_idx += 1
        cap.release()
    finally:
        tmp_path.unlink(missing_ok=True)

    avg_lat = round(sum(x["latency_ms"] for x in timeline) / max(len(timeline), 1), 2)
    return VideoAnalysisResponse(
        frames_analyzed=len(timeline),
        duration_sec=duration_sec,
        avg_latency_ms=avg_lat,
        transcript="".join(transcript_chars),
        timeline=timeline,
    )


@app.websocket("/ws/live")
async def ws_live(websocket: WebSocket) -> None:
    await websocket.accept()
    smooth_cfg = POLICY.get("temporal_smoothing", {})
    smoother = TemporalSmoother(
        window_frames=int(smooth_cfg.get("window_frames", 7)),
        min_votes=int(smooth_cfg.get("min_consistent_votes", 4)),
        conf_floor=float(smooth_cfg.get("confidence_floor", 0.65)),
        cooldown_ms=int(smooth_cfg.get("append_letter_cooldown_ms", 1200)),
    )
    eng = get_engine()
    try:
        while True:
            raw_msg = await websocket.receive_text()
            payload = json.loads(raw_msg)
            if payload.get("action") == "reset":
                smoother.reset()
                await websocket.send_json({"type": "reset_ack"})
                continue

            smoother.update_config(
                window_frames=payload.get("window_frames"),
                min_votes=payload.get("min_votes"),
                conf_floor=payload.get("conf_floor"),
                cooldown_ms=payload.get("cooldown_ms"),
            )
            img_b64 = str(payload.get("image_base64", ""))
            if not img_b64:
                continue
            b64 = img_b64.split(",", 1)[-1]
            try:
                raw_bytes = base64.b64decode(b64)
                with Image.open(io.BytesIO(raw_bytes)) as im:
                    pred = eng.predict_pil(
                        im,
                        roi_crop=bool(payload.get("roi_crop", True)),
                        roi_ratio=float(payload.get("roi_ratio", 0.76)),
                    )
            except Exception as exc:
                await websocket.send_json({"type": "error", "detail": str(exc)})
                continue

            smooth_state = smoother.push(pred["predicted_label"], pred["confidence"])
            await websocket.send_json({
                "type": "prediction",
                "prediction": pred,
                "smoothing": smooth_state,
            })
    except WebSocketDisconnect:
        return
