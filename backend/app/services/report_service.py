from __future__ import annotations

from pathlib import Path
from typing import Any

from backend.app.core.config import PLOTS_DIR, REPORTS_DIR, load_csv_rows, load_json
from backend.app.services.prediction_service import METADATA, POLICY, SAMPLE_SIGNS


def build_metadata_payload() -> dict[str, Any]:
    samples_out = [{**s, "image_url": f"/samples/{Path(s['image_file']).name}"} for s in SAMPLE_SIGNS]
    return {
        "metadata": METADATA,
        "policy": POLICY,
        "samples": samples_out,
        "leakage_audit": load_json(REPORTS_DIR / "leakage_audit.json", {}),
    }


def build_reports_payload() -> dict[str, Any]:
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
