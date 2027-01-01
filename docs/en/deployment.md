# Deployment & Production Readiness Guide — SignLite BISINDO

## 1. Deployment Readiness Status
- **Local Workstation (Windows/Linux/macOS):** **Ready & Verified** (`uvicorn` + `vite`).
- **Public Cloud Production:** **Not Yet Production-Hardened** — requires HTTPS reverse proxy, restricted `CORS_ORIGINS`, upload size limits, and containerization (planned).

## 2. Environment Variables (`.env.example`)
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `API_HOST` | `127.0.0.1` | Uvicorn bind address (`0.0.0.0` behind container/VM proxy) |
| `API_PORT` | `8000` | FastAPI listening port |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed frontend origins |
| `ONNX_INTRA_OP_THREADS` | `4` | ONNX Runtime CPU intra-op thread count |
| `DEFAULT_CONFIDENCE_FLOOR` | `0.65` | Reference temporal smoothing confidence floor |
| `DEFAULT_ROI_RATIO` | `0.76` | Reference centered ROI crop ratio |

## 3. Production Build Commands
```powershell
# 1. Build static frontend bundle -> frontend/dist/
Set-Location frontend
npm run build
Set-Location ..

# 2. Serve FastAPI backend
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

## 4. Mandatory HTTPS & Reverse Proxy Rules
Modern browsers block `navigator.mediaDevices.getUserMedia` on any non-`localhost` origin unless served over **HTTPS**. Your Nginx/Caddy configuration must:
- Terminate valid TLS/HTTPS certificates.
- Serve static files from `frontend/dist/`.
- Proxy `/api/`, `/samples/`, and `/plots/` to `http://127.0.0.1:8000`.
- Proxy `/ws/` with WebSocket `Upgrade` and `Connection: upgrade` headers.

## 5. Pre-Production Checklist
- [ ] Lock `CORS_ORIGINS` to explicit production origins (never `*`).
- [ ] Configure proxy upload limits (e.g., `client_max_body_size 25M` for video clips).
- [ ] Add automated tests for WebSocket streaming and video upload.
- [ ] Integrate an automatic hand-ROI detector to handle real-world camera domain shift.
