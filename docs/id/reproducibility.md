# Reproducibility, Backup & Disaster Recovery — SignLite BISINDO

## 1. Jaminan Reproducibility Eksperimen
- **Global Seed:** `SEED = 42` pada `random`, `numpy`, `torch`, `torch.cuda`, `train_test_split`, dan bootstrap CI.
- **Determinisme CUDA:** `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark = False`.
- **Lingkungan Training Terverifikasi:** Kaggle Notebook · Tesla T4 GPU · `PyTorch 2.11.0+cu130` · `ONNX Runtime 1.32.0`.
- **Lingkungan Serving Lokal Terverifikasi:** Windows x64 · `Python 3.11.9` · `onnxruntime 1.32.0` · `fastapi 0.170.8` · `pytest 9.2.0` · `Vite 5.4.21`.

## 2. Verifikasi Integritas Checksum (SHA-256)
Setiap artefak yang diekspor dari Kaggle dicatat checksum SHA-256-nya di `reports/artifact_manifest.json`. Untuk memverifikasi keutuhan seluruh file lokal tanpa ragu, jalankan perintah PowerShell ini di root repository:

```powershell
$manifest = Get-Content .\reports\artifact_manifest.json | ConvertFrom-Json
$failed = 0
foreach ($item in $manifest) {
    if ($item.path -like "models/*.pt") { continue } # Checkpoint .pt di-ignore Git
    if (Test-Path $item.path) {
        $actual = (Get-FileHash $item.path -Algorithm SHA256).Hash.ToLower()
        if ($actual -ne $item.sha256.ToLower()) {
            Write-Host "[MISMATCH] $($item.path)" -ForegroundColor Red
            $failed++
        }
    } else {
        Write-Host "[MISSING]  $($item.path)" -ForegroundColor Yellow
    }
}
if ($failed -eq 0) { Write-Host "[PASS] Seluruh file artefak terverifikasi SHA-256 cocok 100%." -ForegroundColor Green }
```

## 3. Strategi Backup
| Aset | Lokasi Primer | Lokasi Backup | Frekuensi |
| :--- | :--- | :--- | :--- |
| Kode, Dokumentasi, `signlite_bisindo.onnx` (`5,9 MB`), `reports/`, `assets/plots/`, Notebook | Lokal `D:\porto\100 day\day 81` | **GitHub** (`MENSTRUE/signlite-bisindo`) | Setiap selesai fase (`git push`) |
| Artefak Kaggle Lengkap (termasuk 3 checkpoint `.pt`) | `day81_signlite_bisindo_artifacts.zip` (`52,46 MB`, di-ignore Git) | Kaggle Notebook Output + penyimpanan eksternal/cloud pribadi | Setiap rilis model |
| Raw Dataset Curated (4 sumber) | `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` | Kaggle Dataset (`loliwibu/day-81-dataset`) + 4 URL hulu Kaggle | Statis (tidak berubah) |

## 4. Panduan Disaster Recovery (Pemulihan Proyek dari Nol)
### Skenario A — Laptop Hilang / Ganti Mesin (Jalankan Inferensi Tanpa Training Ulang)
Waktu pemulihan estimasi: **< 5 menit**.
```powershell
git clone https://github.com/MENSTRUE/signlite-bisindo.git
Set-Location signlite-bisindo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python -m pytest -v

Set-Location frontend
npm install
npm run build
Set-Location ..

.\scripts\run_local.ps1
```
Karena `models/signlite_bisindo.onnx` (`5,9 MB`) sudah ada di GitHub, seluruh aplikasi langsung berjalan tanpa perlu mengunduh dataset atau melatih ulang model.

### Skenario B — Pemulihan Training Penuh (Jika Model ONNX Rusak/Perlu Retraining)
1. Unduh ulang 4 dataset hulu Kaggle yang tercantum di [`dataset_provenance.md`](dataset_provenance.md) ke folder `dataset_81_1`..`dataset_81_4` (atau pasang kembali input Kaggle `loliwibu/day-81-dataset`).
2. Impor `notebooks/day81_signlite_bisindo.ipynb` ke Kaggle Code (GPU T4 + Internet ON) lalu klik **Run All**.
3. Unduh `/kaggle/working/day81_signlite_bisindo_artifacts.zip` dan ekstrak folder `models/`, `reports/`, dan `assets/` ke root repository lokal.
4. Jalankan skrip verifikasi SHA-256 (Bagian 2) dan `python -m pytest -v`.
