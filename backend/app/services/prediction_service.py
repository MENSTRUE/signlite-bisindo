from __future__ import annotations

import base64
import io
import tempfile
import time
from pathlib import Path
from typing import Any

import cv2
from PIL import Image

from backend.app.core.config import (
    META_PATH,
    ONNX_INTRA_OP_THREADS,
    ONNX_PATH,
    POLICY_PATH,
    ROOT_DIR,
    SAMPLES_JSON,
    load_json,
)
from backend.app.inference.onnx_engine import SignLiteEngine
from backend.app.inference.smoother import TemporalSmoother

START_TIME = time.time()
METADATA = load_json(META_PATH, {})
POLICY = load_json(POLICY_PATH, {})
SAMPLE_SIGNS = load_json(SAMPLES_JSON, [])
CLASSES: list[str] = METADATA.get("classes") or POLICY.get("classes") or list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
IMG_SIZE = int(POLICY.get("preprocessing", {}).get("img_size", 224))

_ENGINE: SignLiteEngine | None = None


def get_engine() -> SignLiteEngine:
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = SignLiteEngine(
            onnx_path=ONNX_PATH,
            classes=CLASSES,
            img_size=IMG_SIZE,
            mean=METADATA.get("imagenet_mean"),
            std=METADATA.get("imagenet_std"),
            intra_op_threads=ONNX_INTRA_OP_THREADS,
        )
    return _ENGINE


def predict_image_bytes(raw: bytes, roi_crop: bool = False, roi_ratio: float = 0.76) -> dict[str, Any]:
    with Image.open(io.BytesIO(raw)) as im:
        return get_engine().predict_pil(im, roi_crop=roi_crop, roi_ratio=roi_ratio)


def predict_base64_frame(image_base64: str, roi_crop: bool = True, roi_ratio: float = 0.76) -> dict[str, Any]:
    b64 = image_base64.split(",", 1)[-1]
    raw = base64.b64decode(b64)
    return predict_image_bytes(raw, roi_crop=roi_crop, roi_ratio=roi_ratio)


def predict_heldout_sample(sample_id: str) -> dict[str, Any]:
    match = next((s for s in SAMPLE_SIGNS if s["id"] == sample_id), None)
    if match is None:
        raise KeyError(f"Sample {sample_id} not found.")
    img_path = ROOT_DIR / match["image_file"]
    if not img_path.exists():
        raise FileNotFoundError(f"Sample image missing: {img_path}")
    with Image.open(img_path) as im:
        res = get_engine().predict_pil(im, roi_crop=False)
    res["true_label"] = match["true_label"]
    res["sample_id"] = sample_id
    return res


def analyze_video_bytes(raw: bytes, filename: str, sample_fps: float = 3.0, conf_floor: float = 0.65) -> dict[str, Any]:
    suffix = Path(filename or "clip.mp4").suffix or ".mp4"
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
            raise ValueError("Unable to decode uploaded video.")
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
    return {
        "frames_analyzed": len(timeline),
        "duration_sec": duration_sec,
        "avg_latency_ms": avg_lat,
        "transcript": "".join(transcript_chars),
        "timeline": timeline,
    }
