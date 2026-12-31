from __future__ import annotations

import base64
import io
import json
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
PLOTS_DIR = ROOT_DIR / "assets" / "plots"
SAMPLES_DIR = MODELS_DIR / "sample_images"

ONNX_PATH = MODELS_DIR / "signlite_bisindo.onnx"
META_PATH = MODELS_DIR / "model_metadata.json"
POLICY_PATH = MODELS_DIR / "gesture_policy.json"
SAMPLES_JSON = MODELS_DIR / "sample_signs.json"


def _load_json(path: Path, default: Any) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


METADATA = _load_json(META_PATH, {})
POLICY = _load_json(POLICY_PATH, {})
SAMPLE_SIGNS = _load_json(SAMPLES_JSON, [])

CLASSES: list[str] = METADATA.get("classes") or POLICY.get("classes") or list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
IMG_SIZE: int = int(POLICY.get("preprocessing", {}).get("img_size", 224))
MEAN = np.array(METADATA.get("imagenet_mean", [0.485, 0.456, 0.406]), dtype=np.float32).reshape(1, 1, 3)
STD = np.array(METADATA.get("imagenet_std", [0.229, 0.224, 0.225]), dtype=np.float32).reshape(1, 1, 3)

if not ONNX_PATH.exists():
    raise RuntimeError(f"ONNX model not found at {ONNX_PATH}.")

SESSION = ort.InferenceSession(str(ONNX_PATH), providers=["CPUExecutionProvider"])
INPUT_NAME = SESSION.get_inputs()[0].name
OUTPUT_NAME = SESSION.get_outputs()[0].name

app = FastAPI(title="SignLite BISINDO API", version="1.0.0")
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


class FrameRequest(BaseModel):
    image_base64: str
    roi_crop: bool = True


def preprocess_pil(im: Image.Image, roi_crop: bool = False) -> np.ndarray:
    im = ImageOps.exif_transpose(im).convert("RGB")
    if roi_crop:
        w, h = im.size
        side = int(min(w, h) * 0.78)
        left = max(0, (w - side) // 2)
        top = max(0, (h - side) // 2)
        im = im.crop((left, top, left + side, top + side))
    im = im.resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    arr = (arr - MEAN) / STD
    chw = np.transpose(arr, (2, 0, 1))[None, ...]
    return np.ascontiguousarray(chw, dtype=np.float32)


def infer_tensor(x: np.ndarray) -> dict[str, Any]:
    t0 = time.perf_counter()
    logits = SESSION.run([OUTPUT_NAME], {INPUT_NAME: x})[0][0]
    latency_ms = (time.perf_counter() - t0) * 1000.0
    shifted = logits - np.max(logits)
    probs = np.exp(shifted) / np.sum(np.exp(shifted))
    top_idx = np.argsort(probs)[::-1][:5]
    top_k = [{"label": CLASSES[int(i)], "confidence": round(float(probs[int(i)]), 4)} for i in top_idx]
    return {
        "predicted_label": top_k[0]["label"],
        "confidence": top_k[0]["confidence"],
        "top_k": top_k,
        "latency_ms": round(latency_ms, 2),
    }


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "model": METADATA.get("champion_model", "mobilenet_v3_small"),
        "num_classes": len(CLASSES),
        "provider": "CPUExecutionProvider",
    }


@app.get("/api/metadata")
def get_metadata() -> dict[str, Any]:
    samples_out = [{**s, "image_url": f"/samples/{Path(s['image_file']).name}"} for s in SAMPLE_SIGNS]
    return {
        "metadata": METADATA,
        "policy": POLICY,
        "samples": samples_out,
        "leakage_audit": _load_json(REPORTS_DIR / "leakage_audit.json", {}),
    }


@app.post("/api/predict/image")
async def predict_image(file: UploadFile = File(...), roi_crop: bool = False) -> dict[str, Any]:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")
    try:
        with Image.open(io.BytesIO(raw)) as im:
            x = preprocess_pil(im, roi_crop=roi_crop)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc
    return infer_tensor(x)


@app.post("/api/predict/frame")
def predict_frame(req: FrameRequest) -> dict[str, Any]:
    b64 = req.image_base64.split(",", 1)[-1]
    try:
        raw = base64.b64decode(b64)
        with Image.open(io.BytesIO(raw)) as im:
            x = preprocess_pil(im, roi_crop=req.roi_crop)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid base64 frame: {exc}") from exc
    return infer_tensor(x)


@app.get("/api/predict/sample/{sample_id}")
def predict_sample(sample_id: str) -> dict[str, Any]:
    match = next((s for s in SAMPLE_SIGNS if s["id"] == sample_id), None)
    if match is None:
        raise HTTPException(status_code=404, detail="Sample not found.")
    img_path = ROOT_DIR / match["image_file"]
    if not img_path.exists():
        raise HTTPException(status_code=404, detail="Sample image file missing.")
    with Image.open(img_path) as im:
        x = preprocess_pil(im, roi_crop=False)
    res = infer_tensor(x)
    res["true_label"] = match["true_label"]
    res["sample_id"] = sample_id
    return res


@app.post("/api/predict/video")
async def predict_video(file: UploadFile = File(...), sample_fps: float = 3.0) -> dict[str, Any]:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty video uploaded.")
    suffix = Path(file.filename or "clip.mp4").suffix or ".mp4"
    conf_floor = float(POLICY.get("temporal_smoothing", {}).get("confidence_floor", 0.65))
    min_votes = int(POLICY.get("temporal_smoothing", {}).get("min_consistent_votes", 3))

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(raw)
        tmp_path = Path(tmp.name)

    try:
        cap = cv2.VideoCapture(str(tmp_path))
        if not cap.isOpened():
            raise HTTPException(status_code=400, detail="Unable to decode uploaded video.")
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
        step = max(1, int(round(fps / max(sample_fps, 0.5))))
        timeline: list[dict[str, Any]] = []
        frame_idx = 0
        while len(timeline) < 120:
            ok, frame_bgr = cap.read()
            if not ok:
                break
            if frame_idx % step == 0:
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                pred = infer_tensor(preprocess_pil(Image.fromarray(rgb), roi_crop=False))
                timeline.append({
                    "time_sec": round(frame_idx / max(fps, 1.0), 2),
                    "label": pred["predicted_label"],
                    "confidence": pred["confidence"],
                    "latency_ms": pred["latency_ms"],
                })
            frame_idx += 1
        cap.release()
    finally:
        tmp_path.unlink(missing_ok=True)

    transcript_letters: list[str] = []
    window: list[str] = []
    last_emitted = ""
    for item in timeline:
        if item["confidence"] >= conf_floor:
            window.append(item["label"])
            if len(window) > 5:
                window.pop(0)
            top_lbl, votes = Counter(window).most_common(1)[0]
            if votes >= min(min_votes, 3) and top_lbl != last_emitted:
                transcript_letters.append(top_lbl)
                last_emitted = top_lbl

    return {"frames_analyzed": len(timeline), "transcript": "".join(transcript_letters), "timeline": timeline}
