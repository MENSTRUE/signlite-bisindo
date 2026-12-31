from __future__ import annotations

import math
import os
import time
from collections import Counter, deque
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps


class TemporalSmoother:
    def __init__(
        self,
        window_frames: int = 7,
        min_votes: int = 4,
        conf_floor: float = 0.65,
        cooldown_ms: int = 1200,
    ) -> None:
        self.window_frames = max(3, int(window_frames))
        self.min_votes = max(2, min(int(min_votes), self.window_frames))
        self.conf_floor = float(conf_floor)
        self.cooldown_ms = max(250, int(cooldown_ms))
        self.window: deque[str] = deque(maxlen=self.window_frames)
        self.last_emit_ts_ms: float = 0.0
        self.last_emitted_label: str = ""

    def update_config(
        self,
        window_frames: int | None = None,
        min_votes: int | None = None,
        conf_floor: float | None = None,
        cooldown_ms: int | None = None,
    ) -> None:
        if window_frames is not None and int(window_frames) != self.window_frames:
            self.window_frames = max(3, min(15, int(window_frames)))
            self.window = deque(list(self.window)[-self.window_frames :], maxlen=self.window_frames)
        if min_votes is not None:
            self.min_votes = max(2, min(int(min_votes), self.window_frames))
        if conf_floor is not None:
            self.conf_floor = max(0.2, min(0.98, float(conf_floor)))
        if cooldown_ms is not None:
            self.cooldown_ms = max(250, min(4000, int(cooldown_ms)))

    def reset(self) -> None:
        self.window.clear()
        self.last_emit_ts_ms = 0.0
        self.last_emitted_label = ""

    def push(self, label: str, confidence: float, now_ms: float | None = None) -> dict[str, Any]:
        now = time.time() * 1000.0 if now_ms is None else now_ms
        if confidence >= self.conf_floor:
            self.window.append(label)
        elif len(self.window) > 0:
            self.window.popleft()

        if not self.window:
            return {
                "stable_label": None,
                "votes": 0,
                "required_votes": self.min_votes,
                "window_size": self.window_frames,
                "stability_ratio": 0.0,
                "locked_letter": None,
                "cooldown_remaining_ms": 0,
            }

        best_label, best_votes = Counter(self.window).most_common(1)[0]
        elapsed = now - self.last_emit_ts_ms
        cooldown_rem = max(0.0, self.cooldown_ms - elapsed)
        locked = None
        if best_votes >= self.min_votes and cooldown_rem <= 0.0:
            locked = best_label
            self.last_emitted_label = best_label
            self.last_emit_ts_ms = now
            self.window.clear()
            cooldown_rem = float(self.cooldown_ms)

        return {
            "stable_label": best_label,
            "votes": int(best_votes),
            "required_votes": self.min_votes,
            "window_size": self.window_frames,
            "stability_ratio": round(min(1.0, best_votes / max(self.min_votes, 1)), 3),
            "locked_letter": locked,
            "cooldown_remaining_ms": int(round(cooldown_rem)),
        }


class SignLiteEngine:
    def __init__(
        self,
        onnx_path: Path,
        classes: list[str],
        img_size: int = 224,
        mean: list[float] | None = None,
        std: list[float] | None = None,
    ) -> None:
        if not onnx_path.exists():
            raise RuntimeError(f"ONNX model not found at {onnx_path}")
        self.onnx_path = onnx_path
        self.classes = classes
        self.img_size = int(img_size)
        self.mean = np.array(mean or [0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 1, 3)
        self.std = np.array(std or [0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 1, 3)

        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        opts.intra_op_num_threads = min(4, os.cpu_count() or 2)
        self.session = ort.InferenceSession(
            str(onnx_path), sess_options=opts, providers=["CPUExecutionProvider"]
        )
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name
        self.warmup_latency_ms = self._warmup()

    def _warmup(self) -> float:
        dummy = np.zeros((1, 3, self.img_size, self.img_size), dtype=np.float32)
        lats = []
        for _ in range(5):
            t0 = time.perf_counter()
            self.session.run([self.output_name], {self.input_name: dummy})
            lats.append((time.perf_counter() - t0) * 1000.0)
        return round(float(np.median(lats)), 3)

    def preprocess(self, im: Image.Image, roi_crop: bool = False, roi_ratio: float = 0.76) -> np.ndarray:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if roi_crop:
            w, h = im.size
            side = max(32, int(min(w, h) * max(0.4, min(1.0, roi_ratio))))
            left = max(0, (w - side) // 2)
            top = max(0, (h - side) // 2)
            im = im.crop((left, top, left + side, top + side))
        im = im.resize((self.img_size, self.img_size), Image.Resampling.BILINEAR)
        arr = np.asarray(im, dtype=np.float32) / 255.0
        arr = (arr - self.mean) / self.std
        chw = np.transpose(arr, (2, 0, 1))[None, ...]
        return np.ascontiguousarray(chw, dtype=np.float32)

    def predict_pil(self, im: Image.Image, roi_crop: bool = False, roi_ratio: float = 0.76) -> dict[str, Any]:
        x = self.preprocess(im, roi_crop=roi_crop, roi_ratio=roi_ratio)
        t0 = time.perf_counter()
        logits = self.session.run([self.output_name], {self.input_name: x})[0][0]
        latency_ms = (time.perf_counter() - t0) * 1000.0

        shifted = logits - np.max(logits)
        exp_v = np.exp(shifted)
        probs = exp_v / np.sum(exp_v)

        top_idx = np.argsort(probs)[::-1][:5]
        top_k = [
            {"label": self.classes[int(i)], "confidence": round(float(probs[int(i)]), 4)}
            for i in top_idx
        ]
        top1 = float(probs[int(top_idx[0])])
        top2 = float(probs[int(top_idx[1])]) if len(top_idx) > 1 else 0.0
        ent = -float(np.sum(probs * np.log(np.clip(probs, 1e-9, 1.0))))
        norm_ent = ent / math.log(max(len(self.classes), 2))

        return {
            "predicted_label": top_k[0]["label"],
            "confidence": round(top1, 4),
            "margin": round(max(0.0, top1 - top2), 4),
            "entropy": round(norm_ent, 4),
            "top_k": top_k,
            "latency_ms": round(latency_ms, 2),
        }
