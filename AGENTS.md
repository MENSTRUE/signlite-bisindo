# AGENTS.md — Operational Guidelines for Coding Agents

## 1. Source of Truth
- **Model Artifacts:** `models/signlite_bisindo.onnx`, `models/model_metadata.json`, `models/gesture_policy.json`, `models/sample_signs.json`.
- **Experiment Audits:** `reports/leakage_audit.json`, `reports/dataset_audit.json`, `reports/auxiliary_sources_audit.json`, `reports/validation_comparison.csv`, `reports/test_metrics.json`, `reports/onnx_validation.json`, `reports/artifact_manifest.json`.
- **Training Pipeline:** `notebooks/day81_signlite_bisindo.ipynb`.
- Never fabricate, round up, or alter benchmark metrics without re-running the notebook and regenerating `reports/`.

## 2. Fixed Repository Structure
Do not rename, remove, or flatten root folders (`notebooks/`, `models/`, `reports/`, `assets/`, `backend/`, `frontend/`, `docs/`, `scripts/`).
- Never create a `datasets/` folder inside the repository.
- Keep backend modules strictly inside `backend/app/{api/routes,core,inference,schemas,services}/` and tests inside `backend/tests/`.
- Keep frontend modules strictly inside `frontend/src/{components,pages,hooks,services,types,styles}/` and static assets inside `frontend/public/`.
- Keep helper scripts inside `scripts/` rather than cluttering the repository root.

## 3. Code Modification & Verification Standards
- **Backend Changes:** Run `python -m pytest -v` from the repository root after any edit under `backend/`.
- **Frontend Changes:** Run `npm run build` inside `frontend/` (`tsc -b && vite build`) to confirm zero TypeScript or bundler errors.
- **Model Changes:** Never claim ONNX parity without verifying `max_abs_diff < 1e-4` against PyTorch outputs and updating `reports/onnx_validation.json`.

## 4. Security, Privacy & Integrity Rules
- All webcam frames, uploaded images, and uploaded videos are processed locally in memory or short-lived temporary files that are deleted immediately after inference.
- Never store user camera frames to disk or transmit them to external APIs.
- Always distinguish **verified held-out metrics** from **real-world webcam generalization**, and never claim unverified features or production medical/clinical certification.
