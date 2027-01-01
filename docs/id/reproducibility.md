# Reproducibility, Backup & Disaster Recovery — SignLite BISINDO

## 1. Status Reproducibility Eksperimen
- **Global Seed:** `SEED = 42` pada `random`, `numpy`, `torch`, `torch.cuda`, `train_test_split`, dan bootstrap CI.
- **Determinisme CUDA:** `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark = False`.
- **Lingkungan Training Terverifikasi:** Kaggle Notebook · Tesla T4 GPU · `PyTorch 2.11.0+cu130` · `ONNX Runtime 1.32.0`.
- **Lingkungan Serving Lokal Terverifikasi:** Windows x64, Python 3.11.9; klon bersih Linux, Python 3.13.18 + Node 22.24.0.
- **Versi Teruji:** `requirements.txt` memakai batas bawah (`>=`), jadi instalasi baru bisa mendapat versi berbeda. Versi di Windows yang lulus: `fastapi 0.170.8`, `uvicorn 0.58.0`, `starlette 1.11.2`, `onnxruntime 1.32.0`, `numpy 2.4.6`, `pillow 13.0.0`, `opencv-python-headless 5.1.0.95`, `pydantic 2.14.4`, `pytest 9.2.0`, `httpx 0.29.0`, `react 18.3.1`, `vite 5.4.21`, `typescript 5.9.3`.
- **Batas Klaim:** Training ulang belum pernah diuji. Daftar file per split tidak diekspor, dan urutan file notebook berasal dari `rglob` tanpa pengurutan, sehingga split bisa berbeda walau seed sama.

## 2. Verifikasi Integritas Checksum (SHA-256)
Checksum 33 artefak ada di `reports/artifact_manifest.json`.

> **Penting di Windows:** dengan `core.autocrlf=true`, Git mengubah akhir baris dan 18 file teks akan terbaca `[MISMATCH]` walau isinya benar. Clone dengan `git clone -c core.autocrlf=false ...` sebelum memeriksa. File biner (`.onnx`, `.png`, `.jpg`) tidak terpengaruh.

Jalankan dari root repository:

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
| Artefak Kaggle Lengkap (termasuk 3 `.pt`) | `day81_signlite_bisindo_artifacts.zip` (`55.011.055` byte, SHA-256 `9cbd40dfbbf430a7577a87e567be69f51b55a40a307c44753b9146ad3051d31c`) | **Belum terverifikasi** (Kaggle Output / drive eksternal) | Setiap rilis model |
| Dataset Mentah (4 sumber) | `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` | **Belum terverifikasi** (Kaggle `loliwibu/day-81-dataset`) | Statis |

ZIP artefak dan checkpoint `.pt` berada di drive yang sama, jadi itu **bukan** backup. Salin keduanya ke perangkat lain (ganti `E:`):

```powershell
$dst = "E:\backup\day81"
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "D:\porto\100 day\day 81\day81_signlite_bisindo_artifacts.zip" $dst
Copy-Item "D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip" $dst
Get-FileHash "$dst\*.zip" -Algorithm SHA256 | Format-List Path, Hash
```

Setelah hash cocok, catat lokasinya di [`../registri/`](../registri/REGISTRI_MODEL.csv).

## 4. Panduan Disaster Recovery (Pemulihan Proyek dari Nol)
### Skenario A — Laptop Hilang / Ganti Mesin (Jalankan Inferensi Tanpa Training Ulang)
Jalur ini sudah dicoba di klon bersih Linux pada 2 Januari 2027; pada Windows yang benar-benar baru belum diuji. Prasyarat: Git, Python 3.11, Node.js 18+.
```powershell
git clone -c core.autocrlf=false https://github.com/MENSTRUE/signlite-bisindo.git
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
Inferensi langsung berjalan karena model ONNX ada di Git.

### Skenario B — Model Terhapus atau Rusak
Urutan: Git -> ZIP artefak -> backup kedua -> Kaggle Output -> training ulang.

```powershell
git checkout -- models/signlite_bisindo.onnx
(Get-FileHash .\models\signlite_bisindo.onnx -Algorithm SHA256).Hash.ToLower()

# Checkpoint .pt dari ZIP artefak
Expand-Archive .\day81_signlite_bisindo_artifacts.zip "$env:TEMP\day81_artifacts" -Force
Copy-Item "$env:TEMP\day81_artifacts\models\*.pt" .\models\
```

### Skenario C — Dependensi Versi Baru Gagal
Pasang versi yang tercatat di Bagian 1, misalnya `pip install onnxruntime==1.32.0 numpy==2.4.6 fastapi==0.170.8`.

### Skenario D — Training Ulang (Opsi Terakhir)
1. Pakai arsip lokal atau backup lebih dulu dan cocokkan SHA-256-nya. Jika tidak ada, pasang Kaggle `loliwibu/day-81-dataset` atau unduh 4 sumber di [`dataset_provenance.md`](dataset_provenance.md) ke `dataset_81_1`..`dataset_81_4`.
2. Impor `notebooks/day81_signlite_bisindo.ipynb` ke Kaggle Code (GPU T4 + Internet ON) lalu klik **Run All**.
3. Unduh `/kaggle/working/day81_signlite_bisindo_artifacts.zip` dan ekstrak folder `models/`, `reports/`, dan `assets/` ke root repository lokal.
4. Hash hasil latih baru akan berbeda dari manifest lama. Bandingkan metriknya, jalankan `python -m pytest -v`, lalu perbarui registri.
5. Disarankan memperbaiki split (*group split*) lebih dulu; lihat [`limitations.md`](limitations.md).
