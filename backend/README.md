# Backend — Layanan Modular FastAPI ONNX Runtime CPU (`backend/`)

Backend bertugas melayani inferensi model `models/signlite_bisindo.onnx` secara lokal di CPU melalui REST API dan WebSocket, menyediakan metadata/laporan audit, serta menjamin validasi input dan privasi media pengguna.

## Arsitektur Modular (`backend/app/`)
```text
backend/
├── README.md
├── AGENTS.md
├── requirements.txt
├── app/
│   ├── main.py                         # App factory, lifespan warm-up, CORS, router & static mount
│   ├── api/routes/
│   │   ├── health.py                   # GET /api/health
│   │   ├── reports.py                  # GET /api/metadata, GET /api/reports
│   │   └── inference.py                # REST /api/predict/* & WS /ws/live
│   ├── core/
│   │   └── config.py                   # Path resolver, CORS_ORIGINS, ONNX threads, loader JSON/CSV
│   ├── inference/
│   │   ├── onnx_engine.py              # SignLiteEngine (ORT_ENABLE_ALL, preprocess, softmax, margin, entropy)
│   │   └── smoother.py                 # TemporalSmoother (sliding window majority vote + cooldown)
│   ├── schemas/
│   │   └── prediction.py               # Kontrak Pydantic v2 (strict validation)
│   └── services/
│       ├── prediction_service.py       # Orkestrasi gambar, base64, sampel held-out, dan video OpenCV
│       └── report_service.py           # Pembangun payload metadata dan agregasi reports/
└── tests/
    └── test_api.py                     # Automated pytest + FastAPI TestClient
```

## Kontrak Endpoint API
| Method / Proto | Path | Deskripsi | Status Pengujian |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Status layanan, nama model, jumlah kelas (`26`), provider CPU, latensi *warm-up*, uptime | Teruji (`pytest` + Live UI) |
| `GET` | `/api/metadata` | Metadata model, `gesture_policy.json`, daftar 8 sampel, `leakage_audit.json` | Teruji (`pytest` + Live UI) |
| `GET` | `/api/reports` | Seluruh JSON/CSV audit di `reports/` dan daftar gambar `/plots/*.png` | Teruji (`pytest` + Live UI) |
| `POST` | `/api/predict/image` | Upload gambar (`file`), query `roi_crop` (bool), `roi_ratio` (`0.4–1.0`) | Teruji (`pytest`) |
| `POST` | `/api/predict/frame` | JSON `{image_base64, roi_crop, roi_ratio}` — fallback HTTP untuk webcam, tanpa *smoothing* | Teruji manual (belum di `pytest`) |
| `GET` | `/api/predict/sample/{sample_id}` | Inferensi 1-klik sampel *held-out* (`SIGN-81-001`..`SIGN-81-008`) | Teruji (`pytest` + Live UI) |
| `POST` | `/api/predict/video` | Upload video (`file`), query `sample_fps` (`0.5–10.0`), `conf_floor` (`0.2–0.98`); maksimal 150 frame tersampel | Teruji manual dengan video sintetis — **belum dengan klip BISINDO nyata** |
| `WS` | `/ws/live` | Streaming base64 frame real-time + `TemporalSmoother` stateful + aksi `reset` | Teruji manual (belum di `pytest`) |

## Keamanan & Penanganan Media
- Gambar dan base64 diproses tanpa disimpan permanen. Unggahan multipart di atas 1 MB dapat ditulis sementara ke disk oleh Starlette.
- Unggahan video menggunakan `tempfile.NamedTemporaryFile` yang **selalu dihapus** dalam blok `finally`.
- `CORS_ORIGINS` dibaca dari environment. File `.env` **tidak** dimuat otomatis; jalankan `uvicorn ... --env-file .env`, karena tanpa itu nilainya `*` (lihat [`../.env.example`](../.env.example)).
- Belum ada autentikasi, *rate limiting*, atau batas ukuran unggahan.

## Setup, Pengujian & Menjalankan (PowerShell)
```powershell
Set-Location "D:\porto\100 day\day 81"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt

# Jalankan automated test
python -m pytest -v

# Jalankan server lokal (:8000)
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
Dokumentasi OpenAPI interaktif tersedia di `http://127.0.0.1:8000/docs`.

## Troubleshooting Backend
- **`RuntimeError: ONNX model not found`:** Pastikan `models/signlite_bisindo.onnx` ada di root repository (ekstrak ulang dari `day81_signlite_bisindo_artifacts.zip` atau `git checkout -- models/signlite_bisindo.onnx`).
- **`ModuleNotFoundError: No module named 'backend'`:** Pastikan `uvicorn` dan `pytest` selalu dijalankan dari direktori root proyek, bukan dari dalam folder `backend/`.
