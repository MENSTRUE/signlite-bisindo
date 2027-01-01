# Reproducibility, Backup & Disaster Recovery — SignLite BISINDO

## 1. Experimental Reproducibility
- **Global Seed:** `SEED = 42` across `random`, `numpy`, `torch`, `torch.cuda`, `train_test_split`, and bootstrap CI.
- **Deterministic cuDNN:** `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark = False`.
- **Verified Training Environment:** Kaggle Notebook · Tesla T4 GPU · `PyTorch 2.11.0+cu130` · `ONNX Runtime 1.32.0`.
- **Verified Local Serving Environment:** Windows x64 · `Python 3.11.9` · `onnxruntime 1.32.0` · `fastapi 0.170.8` · `pytest 9.2.0` · `Vite 5.4.21`.

## 2. SHA-256 Artifact Checksum Verification
Every exported Kaggle artifact is indexed with its SHA-256 checksum in `reports/artifact_manifest.json`. Verify local artifact integrity via PowerShell from the repository root:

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
| Full Kaggle Archive (including 3 `.pt` checkpoints) | `day81_signlite_bisindo_artifacts.zip` (`52.46 MB`, gitignored) | Kaggle Notebook Output + personal external/cloud storage | Every model release |
| Curated Raw Dataset (4 sources) | `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` | Kaggle Dataset (`loliwibu/day-81-dataset`) + 4 upstream Kaggle URLs | Static |

## 4. Disaster Recovery Runbook
### Scenario A — Full Workstation Loss (Restore Local Inference Without Retraining)
Estimated recovery time: **< 5 minutes**.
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
Because `models/signlite_bisindo.onnx` (`5.9 MB`) is tracked in Git, full local CPU inference resumes immediately without downloading raw datasets or retraining.

### Scenario B — Full Retraining Recovery (Model Corruption or Rebuild)
1. Re-download the 4 upstream Kaggle datasets listed in [`dataset_provenance.md`](dataset_provenance.md) into `dataset_81_1`..`dataset_81_4` (or re-attach Kaggle input `loliwibu/day-81-dataset`).
2. Import `notebooks/day81_signlite_bisindo.ipynb` into Kaggle Code (GPU T4 + Internet ON) and click **Run All**.
3. Download `/kaggle/working/day81_signlite_bisindo_artifacts.zip` and extract `models/`, `reports/`, and `assets/` into the repository root.
4. Run the SHA-256 verification script (Section 2) and `python -m pytest -v`.
