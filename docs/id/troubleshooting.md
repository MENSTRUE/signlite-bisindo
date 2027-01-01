# Panduan Troubleshooting — SignLite BISINDO

## 1. Badge Pojok Kanan Atas Bertuliskan `API OFFLINE (:8000)`
- **Penyebab:** Server FastAPI belum berjalan, gagal start karena salah entrypoint, atau port `8000` sedang dipakai proses lain.
- **Pemeriksaan:**
  ```powershell
  Invoke-RestMethod http://127.0.0.1:8000/api/health
  ```
- **Solusi:** Jalankan backend dengan entrypoint standar baru dari root repository:
  ```powershell
  Set-Location "D:\porto\100 day\day 81"
  .\.venv\Scripts\Activate.ps1
  uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
  ```

## 2. Error Vite / TypeScript `TS1382: The character ">" is not valid inside a JSX element`
- **Penyebab:** Menulis tanda panah mentah `->` di dalam teks JSX (bukan di dalam string/ekspresi).
- **Solusi:** Gunakan entitas HTML `&rarr;` atau `&gt;`, lalu verifikasi ulang dengan:
  ```powershell
  Set-Location frontend
  npm run build
  ```

## 3. `ExecutionPolicy` Memblokir `.\scripts\run_local.ps1` atau `Activate.ps1`
- **Penyebab:** Kebijakan eksekusi PowerShell Windows default (`Restricted`).
- **Solusi:**
  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
  .\.venv\Scripts\Activate.ps1
  .\scripts\run_local.ps1
  ```

## 4. `ModuleNotFoundError: No module named 'backend'` saat `pytest` atau `uvicorn`
- **Penyebab:** Perintah dijalankan dari dalam folder `backend\` atau `frontend\`, bukan dari root proyek.
- **Solusi:** Pindah ke root `D:\porto\100 day\day 81` terlebih dahulu, lalu jalankan `python -m pytest -v`.

## 5. Kamera Gagal Menyala (`NotAllowedError` / `NotReadableError`)
- **Penyebab:** Izin kamera di browser ditolak, aplikasi lain (Zoom/OBS/Teams) sedang mengunci webcam, atau dibuka lewat IP LAN non-HTTPS.
- **Solusi:** Buka via `http://localhost:5173/` (bukan IP jaringan), tutup aplikasi kamera lain, lalu klik ikon gembok di address bar browser -> Allow Camera.

## 6. Prediksi Live Webcam Berubah-Ubah / Tidak Stabil
- **Penyebab:** *Domain shift* antara foto *close-up* dataset latih dan sudut pandang lebar webcam laptop.
- **Solusi Mitigasi:**
  1. Aktifkan **Center ROI Crop** dan dekatkan kedua tangan agar memenuhi kotak hijau putus-putus.
  2. Gunakan latar belakang polos dan pencahayaan depan yang merata.
  3. Naikkan slider **Confidence Floor** ke `75%–85%` dan tahan gestur ~1 detik sampai *Temporal Stability Lock* penuh (`4 / 4 votes`).

## 7. Checksum `[MISMATCH]` pada File JSON/CSV Setelah Clone
- **Penyebab:** `core.autocrlf=true` mengubah LF menjadi CRLF pada 18 file teks.
- **Solusi:** `git clone -c core.autocrlf=false https://github.com/MENSTRUE/signlite-bisindo.git`, lalu ulangi pemeriksaan.

## 8. Perubahan di `.env` Tidak Berpengaruh
- **Penyebab:** Backend tidak memuat `.env` otomatis.
- **Solusi:** `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --env-file .env`
- **Verifikasi:** `python -c "import backend.app.core.config as c; print(c.CORS_ORIGINS)"` tanpa environment menampilkan `['*']`; itu perilaku bawaan.

## 9. Transkrip Berisi Huruf Berulang (`AADDD`)
- **Penyebab:** Huruf yang ditahan terkunci lagi setelah *cooldown*.
- **Solusi Sementara:** Turunkan tangan setelah huruf terkunci, atau naikkan *Letter Lock Cooldown*.
