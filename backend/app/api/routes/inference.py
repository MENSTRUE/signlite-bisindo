from __future__ import annotations

import json
from fastapi import APIRouter, File, HTTPException, Query, UploadFile, WebSocket, WebSocketDisconnect

from backend.app.inference.smoother import TemporalSmoother
from backend.app.schemas.prediction import FrameRequest, PredictionResponse, VideoAnalysisResponse
from backend.app.services.prediction_service import (
    POLICY,
    analyze_video_bytes,
    predict_base64_frame,
    predict_heldout_sample,
    predict_image_bytes,
)

router = APIRouter(tags=["inference"])


@router.post("/api/predict/image", response_model=PredictionResponse)
async def predict_image(
    file: UploadFile = File(...),
    roi_crop: bool = Query(default=False),
    roi_ratio: float = Query(default=0.76, ge=0.4, le=1.0),
) -> PredictionResponse:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    try:
        res = predict_image_bytes(raw, roi_crop=roi_crop, roi_ratio=roi_ratio)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {exc}") from exc
    return PredictionResponse(**res)


@router.post("/api/predict/frame", response_model=PredictionResponse)
def predict_frame(req: FrameRequest) -> PredictionResponse:
    try:
        res = predict_base64_frame(req.image_base64, roi_crop=req.roi_crop, roi_ratio=req.roi_ratio)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid base64 frame: {exc}") from exc
    return PredictionResponse(**res)


@router.get("/api/predict/sample/{sample_id}", response_model=PredictionResponse)
def predict_sample(sample_id: str) -> PredictionResponse:
    try:
        res = predict_heldout_sample(sample_id)
    except (KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return PredictionResponse(**res)


@router.post("/api/predict/video", response_model=VideoAnalysisResponse)
async def predict_video(
    file: UploadFile = File(...),
    sample_fps: float = Query(default=3.0, ge=0.5, le=10.0),
    conf_floor: float = Query(default=0.65, ge=0.2, le=0.98),
) -> VideoAnalysisResponse:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded video file is empty.")
    try:
        res = analyze_video_bytes(raw, file.filename or "clip.mp4", sample_fps=sample_fps, conf_floor=conf_floor)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return VideoAnalysisResponse(**res)


@router.websocket("/ws/live")
async def ws_live(websocket: WebSocket) -> None:
    await websocket.accept()
    smooth_cfg = POLICY.get("temporal_smoothing", {})
    smoother = TemporalSmoother(
        window_frames=int(smooth_cfg.get("window_frames", 7)),
        min_votes=int(smooth_cfg.get("min_consistent_votes", 4)),
        conf_floor=float(smooth_cfg.get("confidence_floor", 0.65)),
        cooldown_ms=int(smooth_cfg.get("append_letter_cooldown_ms", 1200)),
    )
    try:
        while True:
            payload = json.loads(await websocket.receive_text())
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
            try:
                pred = predict_base64_frame(
                    img_b64,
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
