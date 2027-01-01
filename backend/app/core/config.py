from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[3]
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
PLOTS_DIR = ROOT_DIR / "assets" / "plots"
SAMPLES_DIR = MODELS_DIR / "sample_images"

ONNX_PATH = MODELS_DIR / "signlite_bisindo.onnx"
META_PATH = MODELS_DIR / "model_metadata.json"
POLICY_PATH = MODELS_DIR / "gesture_policy.json"
SAMPLES_JSON = MODELS_DIR / "sample_signs.json"

CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "*").split(",")
    if o.strip()
]
ONNX_INTRA_OP_THREADS = int(os.getenv("ONNX_INTRA_OP_THREADS", "4"))


def load_json(path: Path, default: Any) -> Any:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def load_csv_rows(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            parsed: dict[str, Any] = {}
            for k, v in row.items():
                if v is None or v == "":
                    parsed[k] = None
                    continue
                low = v.strip().lower()
                if low == "true":
                    parsed[k] = True
                elif low == "false":
                    parsed[k] = False
                else:
                    try:
                        parsed[k] = int(v) if "." not in v and "e" not in low else float(v)
                    except ValueError:
                        parsed[k] = v
            rows.append(parsed)
    return rows
