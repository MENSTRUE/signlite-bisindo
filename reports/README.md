# Reports — Experiment Audits & Metrics

All files in this folder are exported directly from the real Kaggle training run (never hand-edited):
- `auxiliary_sources_audit.json`: Per-source file and class counts across all 4 upstream BISINDO/SIBI folders.
- `leakage_audit.json`: MD5 duplicate removal (`1,514` removed) and cross-split overlap verification (`0`).
- `dataset_audit.json` & `split_summary.csv`: Per-class and per-split sample counts (`7,424 / 1,591 / 1,591`).
- `validation_comparison.csv` & `validation_selection.json`: 5-model validation benchmark and champion lock (`mobilenet_v3_small`).
- `test_metrics.json`, `test_per_class_metrics.csv`, `test_errors_top.csv`: Single held-out test evaluation (99.87% Macro-F1, 100% Top-3 Acc).
- `onnx_validation.json`: ONNX Opset 17 numerical parity and CPU latency benchmark.
- `experiment_config.json` & `artifact_manifest.json`: Seed/hyperparameter config and SHA-256 checksums for all artifacts.
