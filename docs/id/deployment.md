# Panduan Deployment & Kesiapan Produksi — SignLite BISINDO

## 1. Status Kesiapan Deployment
- **Lokal (Windows/Linux/macOS):** **Siap & Terverifikasi** (`uvicorn` + `vite`).
- **Produksi Cloud / Publik:** **Belum Siap Penuh** — memerlukan reverse proxy HTTPS, pembatasan `CORS_ORIGINS`, rate limiting, dan pengemasan Docker (direncanakan).

## 2. Variabel Lingkungan (`.env.example`)
> **Backend tidak memuat `.env` otomatis.** Hanya `CORS_ORIGINS` dan `ONNX_INTRA_OP_THREADS` yang dibaca kode (`backend/app/core/config.py`), dan nilainya harus datang dari environment atau `uvicorn --env-file .env`. Tanpa itu, CORS menjadi `*`. `API_HOST`, `API_PORT`, `DEFAULT_CONFIDENCE_FLOOR`, dan `DEFAULT_ROI_RATIO` **belum dipakai kode**. Kolom *Default* di bawah adalah isi `.env.example`.

| Variabel | Default | Fungsi |
| :--- | :--- | :--- |
| `API_HOST` | `127.0.0.1` | Host bind Uvicorn (`0.0.0.0` di dalam kontainer/VM belakang proxy) |
| `API_PORT` | `8000` | Port backend FastAPI |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Daftar origin frontend yang diizinkan (pisahkan dengan koma) |
| `ONNX_INTRA_OP_THREADS` | `4` | Jumlah thread CPU ONNX Runtime |
| `DEFAULT_CONFIDENCE_FLOOR` | `0.65` | Referensi ambang kepercayaan *temporal smoothing* |
| `DEFAULT_ROI_RATIO` | `0.76` | Referensi rasio crop persegi ROI |

## 3. Build Produksi Frontend & Backend
```powershell
# 1. Build bundle statis frontend -> frontend/dist/
Set-Location frontend
npm run build
Set-Location ..

# 2. Jalankan backend produksi (Windows/Linux)
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 2 --env-file .env
```
*(Catatan: Jika memakai banyak worker, setiap worker memuat sesi ONNX `5,9 MB` sendiri — sangat ringan, namun WebSocket tetap sticky pada worker yang menerima koneksi.)*

## 4. Syarat Wajib HTTPS & Reverse Proxy
Browser modern memblokir akses kamera (`navigator.mediaDevices.getUserMedia`) pada domain selain `localhost` apabila tidak memakai **HTTPS**. Konfigurasi Nginx/Caddy wajib:
- Mengaktifkan TLS/HTTPS (mis. Let's Encrypt).
- Melayani file statis dari `frontend/dist/`.
- Meneruskan `/api/`, `/samples/`, `/plots/` ke `http://127.0.0.1:8000`.
- Meneruskan `/ws/` dengan header `Upgrade` dan `Connection: upgrade` untuk WebSocket.

## 5. Readiness Checklist Sebelum Go-Live Publik
- [ ] Atur `CORS_ORIGINS` spesifik ke domain produksi (bukan `*`).
- [ ] Batasi ukuran maksimum upload di reverse proxy (mis. `client_max_body_size 25M` untuk video).
- [ ] Tambahkan autentikasi dan *rate limiting*.
- [ ] Evaluasi ulang model dengan *group split* dan data eksternal.
- [ ] Tambahkan pengujian otomatis WebSocket & Video upload.
- [ ] Tambahkan tahap deteksi tangan otomatis untuk mengatasi *domain shift* webcam.
