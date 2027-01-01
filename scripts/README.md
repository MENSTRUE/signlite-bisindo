# Scripts — Utilitas Otomatisasi Lokal (`scripts/`)

Direktori ini berisi skrip pembantu operasional untuk lingkungan lokal Windows PowerShell.

## Inventaris Skrip
| File | Fungsi | Prasyarat |
| :--- | :--- | :--- |
| [`run_local.ps1`](run_local.ps1) | Membuka dua jendela PowerShell terpisah untuk menjalankan backend FastAPI (`backend.app.main:app` di `127.0.0.1:8000`) dan frontend Vite (`localhost:5173`). | `.venv` Python sudah terpasang `backend\requirements.txt` dan `frontend\node_modules` sudah terpasang via `npm install`. |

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
- Skrip tidak mengubah file proyek, tidak mengunduh paket, dan hanya mengikat backend ke loopback lokal (`127.0.0.1:8000`).
- Untuk menghentikan server, cukup tutup kedua jendela PowerShell yang dibuka oleh skrip.
