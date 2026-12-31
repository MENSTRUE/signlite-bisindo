from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
PLOTS_DIR = ROOT_DIR / "assets" / "plots"
SAMPLES_DIR = MODELS_DIR / "sample_images"

ONNX_PATH = MODELS_DIR / "signlite_bisindo.onnx"
META_PATH = MODELS_DIR / "model_metadata.json"
POLICY_PATH = MODELS_DIR / "gesture_policy.json"
SAMPLES_JSON = MODELS_DIR / "sample_signs.json"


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


def load_all_reports() -> dict[str, Any]:
    plots = []
    if PLOTS_DIR.exists():
        for p in sorted(PLOTS_DIR.glob("*.png")):
            plots.append({"name": p.stem.replace("_", " ").title(), "file": p.name, "url": f"/plots/{p.name}"})
    return {
        "leakage_audit": load_json(REPORTS_DIR / "leakage_audit.json", {}),
        "dataset_audit": load_json(REPORTS_DIR / "dataset_audit.json", {}),
        "auxiliary_sources": load_json(REPORTS_DIR / "auxiliary_sources_audit.json", {}),
        "validation_selection": load_json(REPORTS_DIR / "validation_selection.json", {}),
        "test_metrics": load_json(REPORTS_DIR / "test_metrics.json", {}),
        "onnx_validation": load_json(REPORTS_DIR / "onnx_validation.json", {}),
        "validation_comparison": load_csv_rows(REPORTS_DIR / "validation_comparison.csv"),
        "per_class_metrics": load_csv_rows(REPORTS_DIR / "test_per_class_metrics.csv"),
        "top_errors": load_csv_rows(REPORTS_DIR / "test_errors_top.csv"),
        "plots": plots,
    }
