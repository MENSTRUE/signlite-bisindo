# Backend — Modular FastAPI ONNX Runtime CPU Service

## Architecture (`backend/app/`)
- `main.py`: FastAPI application factory, lifespan ONNX warm-up, CORS middleware, static mounts (`/samples`, `/plots`), and router registration.
- `core/config.py`: Path resolution, environment variables, and JSON/CSV artifact loaders.
- `inference/onnx_engine.py`: Thread-configured `SignLiteEngine` (`CPUExecutionProvider`, `ORT_ENABLE_ALL`), chirality-preserving preprocessing, Top-5 softmax, margin, and normalized entropy.
- `inference/smoother.py`: Deterministic sliding-window `TemporalSmoother` for live webcam and video stability locking.
- `schemas/prediction.py`: Strict Pydantic v2 request/response contracts.
- `services/prediction_service.py` & `services/report_service.py`: Business logic separating HTTP/WS transport from inference and report aggregation.
- `api/routes/`: Modular endpoints (`health.py`, `inference.py`, `reports.py`) including REST and `WS /ws/live`.
- `tests/test_api.py`: Automated `pytest` verification suite.

## Run & Test
```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -v
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
