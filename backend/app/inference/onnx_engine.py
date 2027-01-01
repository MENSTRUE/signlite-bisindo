from __future__ import annotations

import math
import os
import time
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps


class SignLiteEngine:
    def __init__(
        self,
        onnx_path: Path,
        classes: list[str],
        img_size: int = 224,
        mean: list[float] | None = None,
        std: list[float] | None = None,
        intra_op_threads: int = 4,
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
        opts.intra_op_num_threads = min(intra_op_threads, os.cpu_count() or 2)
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
