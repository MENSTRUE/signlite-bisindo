# Frontend — SignLite BISINDO React + TypeScript Studio

## Architecture (`frontend/src/`)
- `App.tsx`: Top navigation shell, live backend health pill, KPI ribbon, and 4-tab view router.
- `services/apiClient.ts`: Typed HTTP/WebSocket API client connecting to FastAPI (`:8000` via Vite dev proxy).
- `types/api.ts`: TypeScript interfaces matching backend Pydantic schemas.
- `hooks/useSpeech.ts`: Local browser Web Speech TTS hook (`id-ID` & `en-US`).
- `pages/`:
  - `WebcamStudioPage.tsx`: Real-time WebSocket live webcam viewport, ROI overlay, stability lock progress bar, 26-class activation matrix, and transcript export.
  - `ImageInspectorPage.tsx`: Drag-and-drop image upload + 8 held-out test sample cards with `EXACT MATCH` verification.
  - `VideoAnalyzerPage.tsx`: Batch video keyframe decoder with sampling/confidence controls and frame timeline.
  - `AuditDashboardPage.tsx`: Live scientific audit dashboard rendering real reports, per-class F1, dataset provenance links, and plots.
- `components/Icons.tsx`: Lightweight SVG icon components.
- `styles/main.css`: Responsive dark-mode studio stylesheet.

## Run & Build
```powershell
Set-Location frontend
npm install
npm run build
npm run dev
```
