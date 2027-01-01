# Frontend — SignLite BISINDO Studio (`frontend/`)

Antarmuka web interaktif berbasis **React 18 + TypeScript (strict) + Vite 5** yang terhubung langsung ke backend FastAPI (`:8000`) melalui Vite dev proxy (`/api`, `/ws`, `/samples`, `/plots`).

## Stack & Arsitektur (`frontend/src/`)
```text
frontend/
├── README.md
├── AGENTS.md
├── package.json
├── tsconfig.json
├── vite.config.ts                      # Dev proxy :5173 -> :8000 (REST + WebSocket)
├── index.html
├── public/.gitkeep
└── src/
    ├── main.tsx                        # React mount + styles/main.css
    ├── App.tsx                         # Topbar health pill, KPI ribbon, 4-tab navigation
    ├── components/
    │   └── Icons.tsx                   # Komponen ikon SVG tanpa dependensi berat
    ├── pages/
    │   ├── WebcamStudioPage.tsx        # Live Webcam WS/HTTP, ROI overlay, stability lock, 26-letter matrix, TTS
    │   ├── ImageInspectorPage.tsx      # Drag-and-drop image upload + 8 sampel held-out test
    │   ├── VideoAnalyzerPage.tsx       # Batch video upload + FPS/floor slider + frame timeline
    │   └── AuditDashboardPage.tsx      # Live audit dashboard (MD5, 5-model table, A-Z F1, provenance, plots)
    ├── hooks/
    │   └── useSpeech.ts                # Local browser Web Speech API TTS (id-ID & en-US)
    ├── services/
    │   └── apiClient.ts                # Typed REST & WebSocket client
    ├── types/
    │   └── api.ts                      # TypeScript interfaces selaras Pydantic backend
    └── styles/
        └── main.css                    # Responsive dark-mode glassmorphic stylesheet
```

## Penanganan State & Integrasi API
- Saat aplikasi dimuat (`App.tsx`), frontend memanggil `/api/health`, `/api/metadata`, dan `/api/reports` secara paralel. Badge kanan atas menampilkan `API ONLINE` (hijau) jika backend aktif atau `API OFFLINE (:8000)` (kuning) jika mati.
- **Live Webcam (`WebcamStudioPage.tsx`):** Membuka `WS /ws/live` dan secara otomatis melakukan *fallback* ke `POST /api/predict/frame` apabila WebSocket terputus. Hanya elemen `<video>` pratinjau yang dapat di-mirror via CSS; `<canvas>` yang dikirim ke model **tidak pernah dibalik**.
- **Loading, Error & Empty States:** Tersedia status `STANDBY / ANALYZING...`, *error banner* jika izin kamera atau dekode video gagal, serta teks panduan saat belum ada input.

## Setup, Build & Menjalankan (PowerShell)
```powershell
Set-Location "D:\porto\100 day\day 81\frontend"
npm install

# Verifikasi strict TypeScript & build produksi (0 error)
npm run build

# Jalankan dev server (:5173)
npm run dev
```

## Keterbatasan UX yang Diketahui
- Browser membatasi `navigator.mediaDevices.getUserMedia` hanya pada `localhost` atau origin **HTTPS**.
- Suara Bahasa Indonesia pada Web Speech TTS bergantung pada paket suara *Text-to-Speech* yang terpasang di Windows/Chrome/Edge pengguna.
- Belum ada *automated UI test* (Playwright/Vitest); verifikasi saat ini berupa *TypeScript strict build* (`npm run build`) dan uji manual di browser.
