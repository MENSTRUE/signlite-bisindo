# Scripts — Utilitas Otomatisasi Lokal (`scripts/`)

Direktori ini berisi skrip pembantu operasional untuk lingkungan lokal Windows PowerShell.

## Inventaris Skrip
| File | Fungsi | Prasyarat |
| :--- | :--- | :--- |
| [`run_local.ps1`](run_local.ps1) | Membuka dua jendela PowerShell terpisah untuk menjalankan backend FastAPI (`backend.app.main:app` di `127.0.0.1:8000`) dan frontend Vite (`localhost:5173`). | `.venv` Python sudah terpasang `backend\requirements.txt` dan `frontend\node_modules` sudah terpasang via `npm install`. |
| [`audit_near_duplicates.py`](audit_near_duplicates.py) | Mengukur near-duplicate pada arsip dataset dan menulis `reports/near_duplicate_audit.json`. Arsip hanya dibaca. | Arsip dataset lokal (4,2 GB), RAM ±3 GB, dan `pip install scikit-learn`. |

## Cara Penggunaan (PowerShell)
```powershell
Set-Location "D:\porto\100 day\day 81"
.\scripts\run_local.ps1
```
Jika Windows memblokir eksekusi skrip lokal untuk sesi berjalan, izinkan sementara pada proses aktif saja:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\run_local.ps1
```

## Keamanan & Batasan
- `run_local.ps1` tidak mengubah file proyek, tidak mengunduh paket, dan hanya mengikat backend ke loopback lokal (`127.0.0.1:8000`).
- Untuk menghentikan server, cukup tutup kedua jendela PowerShell yang dibuka oleh skrip.
- `run_local.ps1` tidak membaca `.env`, sehingga CORS backend menjadi `*`.

## Menjalankan Audit Near-Duplicate
```powershell
pip install scikit-learn
python scripts\audit_near_duplicates.py "D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip"
```
