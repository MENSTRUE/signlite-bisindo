# System Architecture & API Contracts — SignLite BISINDO

## 1. Architecture Overview
SignLite BISINDO cleanly separates CPU machine-learning inference from the interactive UI via a local client-server architecture:
- **Frontend (`frontend/`, `:5173`):** Modular React 18 + TypeScript (Vite) SPA with 4 pages and built-in dev proxying to FastAPI.
- **Backend (`backend/app/`, `:8000`):** Modular FastAPI ASGI service with lifespan ONNX warm-up, per-connection temporal smoothing, Pydantic v2 validation, and static mounts (`/samples`, `/plots`).

```mermaid
flowchart TB
  subgraph Client["Frontend Studio (React + TS · :5173)"]
    UI1[WebcamStudioPage]
    UI2[ImageInspectorPage]
    UI3[VideoAnalyzerPage]
    UI4[AuditDashboardPage]
    API[services/apiClient.ts]
    TTS[hooks/useSpeech.ts - Local Web Speech]
  end

  subgraph Server["Backend API (FastAPI · :8000)"]
    R1[api/routes/health.py]
    R2[api/routes/reports.py]
    R3[api/routes/inference.py]
    S1[services/prediction_service.py]
    S2[services/report_service.py]
    E1[inference/onnx_engine.py]
    E2[inference/smoother.py]
  end

  subgraph Artifacts["Verified Artifacts (Read-Only)"]
    M1[models/signlite_bisindo.onnx]
    M2[models/gesture_policy.json & model_metadata.json]
    REP[reports/*.json & *.csv + assets/plots/*.png]
  end

  UI1 & UI2 & UI3 & UI4 --> API
  API -->|REST /api/* & WS /ws/live| R1 & R2 & R3
  R1 & R3 --> S1 --> E1 & E2
  R2 --> S2
  E1 --> M1 & M2
  S2 --> REP
  UI1 & UI2 & UI3 --> TTS
```

## 2. Core API Contracts
### `GET /api/health`
```json
{
  "status": "ok",
  "model": "mobilenet_v3_small",
  "num_classes": 26,
  "provider": "CPUExecutionProvider",
  "warmup_latency_ms": 2.034,
  "uptime_seconds": 12.4
}
```

### `POST /api/predict/image` & `GET /api/predict/sample/{sample_id}`
```json
{
  "predicted_label": "G",
  "confidence": 0.9687,
  "margin": 0.9668,
  "entropy": 0.0712,
  "top_k": [
    {"label": "G", "confidence": 0.9687},
    {"label": "U", "confidence": 0.0019}
  ],
  "latency_ms": 4.66,
  "true_label": "G",
  "sample_id": "SIGN-81-003"
}
```

### `WS /ws/live`
- **Client -> Server:** `{"image_base64": "data:image/jpeg;base64,...", "roi_crop": true, "conf_floor": 0.65, "cooldown_ms": 1200}` (or `{"action": "reset"}`).
- **Server -> Client:** `{"type": "prediction", "prediction": {...}, "smoothing": {"stable_label": "A", "votes": 4, "required_votes": 4, "stability_ratio": 1.0, "locked_letter": "A", "cooldown_remaining_ms": 1200}}`.

## 3. Core Dependencies
- **Backend (`backend/requirements.txt`):** `fastapi`, `uvicorn[standard]`, `websockets`, `python-multipart`, `onnxruntime`, `numpy`, `pillow`, `opencv-python-headless`, `pydantic`, `pytest`, `httpx`.
- **Frontend (`frontend/package.json`):** `react` `^18.3.1`, `react-dom` `^18.3.1`, `typescript` `^5.5.3`, `vite` `^5.4.2`, `@vitejs/plugin-react` `^4.3.1`.
