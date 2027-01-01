# Reproducibility, Backup & Disaster Recovery — SignLite BISINDO

## 1. Experimental Reproducibility Status
- **Global Seed:** `SEED = 42` across `random`, `numpy`, `torch`, `torch.cuda`, `train_test_split`, and bootstrap CI.
- **Deterministic cuDNN:** `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark = False`.
- **Verified Training Environment:** Kaggle Notebook · Tesla T4 GPU · `PyTorch 2.11.0+cu130` · `ONNX Runtime 1.32.0`.
- **Verified Local Serving Environment:** Windows x64, Python 3.11.9; clean Linux clone, Python 3.13.18 + Node 22.24.0.
- **Tested Versions:** `requirements.txt` uses lower bounds (`>=`), so a fresh install may resolve differently. Passing Windows versions: `fastapi 0.170.8`, `uvicorn 0.58.0`, `starlette 1.11.2`, `onnxruntime 1.32.0`, `numpy 2.4.6`, `pillow 13.0.0`, `opencv-python-headless 5.1.0.95`, `pydantic 2.14.4`, `pytest 9.2.0`, `httpx 0.29.0`, `react 18.3.1`, `vite 5.4.21`, `typescript 5.9.3`.
- **Claim Boundary:** Retraining has never been re-run. Per-split file lists are not exported and the notebook lists files with unsorted `rglob`, so splits may differ even with the same seed.

## 2. SHA-256 Artifact Checksum Verification
Checksums for 33 artifacts are in `reports/artifact_manifest.json`.

> **On Windows:** with `core.autocrlf=true`, Git rewrites line endings and 18 text files report `[MISMATCH]` even though their content is correct. Clone with `git clone -c core.autocrlf=false ...` before checking. Binary files (`.onnx`, `.png`, `.jpg`) are unaffected.

Run from the repository root:

```powershell
$manifest = Get-Content .\reports\artifact_manifest.json | ConvertFrom-Json
$failed = 0
foreach ($item in $manifest) {
    if ($item.path -like "models/*.pt") { continue } # Raw .pt checkpoints are gitignored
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
if ($failed -eq 0) { Write-Host "[PASS] All tracked artifacts match SHA-256 manifest 100%." -ForegroundColor Green }
```

## 3. Backup Strategy
| Asset | Primary Location | Backup Location | Cadence |
| :--- | :--- | :--- | :--- |
| Code, Docs, `signlite_bisindo.onnx` (`5.9 MB`), `reports/`, `assets/plots/`, Notebook | Local `D:\porto\100 day\day 81` | **GitHub** (`MENSTRUE/signlite-bisindo`) | Every phase (`git push`) |
| Full Kaggle Archive (including 3 `.pt`) | `day81_signlite_bisindo_artifacts.zip` (`55,011,055` bytes, SHA-256 `9cbd40dfbbf430a7577a87e567be69f51b55a40a307c44753b9146ad3051d31c`) | **Unverified** (Kaggle Output / external drive) | Every model release |
| Raw Dataset (4 sources) | `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` | **Unverified** (Kaggle `loliwibu/day-81-dataset`) | Static |

The artifact ZIP and the `.pt` checkpoints share one drive, so that is **not** a backup. Copy both to another device (replace `E:`):

```powershell
$dst = "E:\backup\day81"
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "D:\porto\100 day\day 81\day81_signlite_bisindo_artifacts.zip" $dst
Copy-Item "D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip" $dst
Get-FileHash "$dst\*.zip" -Algorithm SHA256 | Format-List Path, Hash
```

Once the hashes match, record the location in [`../registri/`](../registri/REGISTRI_MODEL.csv).

## 4. Disaster Recovery Runbook
### Scenario A — Full Workstation Loss (Restore Local Inference Without Retraining)
This path was exercised on a clean Linux clone on 2 January 2027; a brand-new Windows machine has not been tested. Prerequisites: Git, Python 3.11, Node.js 18+.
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
Inference works immediately because the ONNX model is in Git.

### Scenario B — Model Deleted or Corrupted
Order: Git -> artifact ZIP -> second backup -> Kaggle Output -> retraining.

```powershell
git checkout -- models/signlite_bisindo.onnx
(Get-FileHash .\models\signlite_bisindo.onnx -Algorithm SHA256).Hash.ToLower()

# .pt checkpoints from the artifact ZIP
Expand-Archive .\day81_signlite_bisindo_artifacts.zip "$env:TEMP\day81_artifacts" -Force
Copy-Item "$env:TEMP\day81_artifacts\models\*.pt" .\models\
```

### Scenario C — Newer Dependencies Break
Install the versions listed in Section 1, e.g. `pip install onnxruntime==1.32.0 numpy==2.4.6 fastapi==0.170.8`.

### Scenario D — Retraining (Last Resort)
1. Use the local archive or backup first and match its SHA-256. Otherwise attach Kaggle `loliwibu/day-81-dataset` or download the 4 sources in [`dataset_provenance.md`](dataset_provenance.md) into `dataset_81_1`..`dataset_81_4`.
2. Import `notebooks/day81_signlite_bisindo.ipynb` into Kaggle Code (GPU T4 + Internet ON) and click **Run All**.
3. Download `/kaggle/working/day81_signlite_bisindo_artifacts.zip` and extract `models/`, `reports/`, and `assets/` into the repository root.
4. New weights will not match the old manifest hashes. Compare metrics, run `python -m pytest -v`, and update the registry.
5. Fixing the split (group split) first is recommended; see [`limitations.md`](limitations.md).
