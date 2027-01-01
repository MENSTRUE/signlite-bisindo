# Backend AGENTS.md

- Entrypoint is strictly `backend.app.main:app` (never place active API routes outside `backend/app/api/routes/`).
- Keep ONNX session loading and preprocessing isolated in `backend/app/inference/onnx_engine.py`.
- Never flip or mirror model input frames in `preprocess()`; two-hand BISINDO signs are chirality-sensitive.
- Always clean up temporary uploaded video files in `finally` blocks.
- Run `python -m pytest -v` after any modification under `backend/`.
