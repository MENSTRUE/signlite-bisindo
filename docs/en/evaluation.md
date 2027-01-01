# Model Evaluation & Error Analysis — SignLite BISINDO

## 1. Evaluation Protocol
- **Strict Split Isolation:** Architecture selection and best-epoch checkpointing relied solely on the **Validation Split** (`n = 1,591`).
- **Single Held-Out Test:** The **Test Split** (`n = 1,591`, `0` MD5 overlap with train/val) was evaluated exactly **once** after locking `mobilenet_v3_small`.
- **Statistical Uncertainty:** 95% confidence intervals for Macro-F1 were estimated via 300 non-parametric bootstrap resamples (`SEED = 42`).

## 2. Held-Out Test Summary (`reports/test_metrics.json`)
| Metric | Verified Value | Notes |
| :--- | :---: | :--- |
| Sample Count (`n`) | `1,591` | 15% of 10,606 unique BISINDO images |
| Macro-F1 | **`0.998737` (99.87%)** | Unweighted mean across all 26 letters `A–Z` |
| Macro-F1 95% Bootstrap CI | **`0.996646 – 1.000000`** | Sampling uncertainty only; does not cover near-duplicate bias |
| Accuracy | **`0.998743` (99.87%)** | 1,589 correct, **2 misclassified** |
| Balanced Accuracy | **`0.998726` (99.87%)** | Macro-averaged recall across 26 classes |
| Top-3 Accuracy | **`1.000000` (100.00%)** | Ground-truth letter always ranked within Top-3 |

## 3. Confusion Matrix & Per-Class Performance
![Confusion Matrix and Per-Letter F1](../../assets/plots/03_test_evaluation.png)

- **Local Audit Artifacts:** Exact per-letter precision, recall, F1, and support reside in `reports/test_per_class_metrics.csv` and render dynamically inside the Studio's **Model & Data Audit** tab.
- **Classes below 1.00 F1:** `U` 0.9913, `R` 0.9916, `J` 0.9920, `V` 0.9922; the other 22 letters score 1.0000.
- **The two errors (`reports/test_errors_top.csv`):**

  | File | Source | Label | Prediction | Confidence |
  | :--- | :--- | :---: | :---: | :---: |
  | `rotate119.jpg` | `dataset_81_1` | U | V | 0.5295 |
  | `rotate123.jpg` | `dataset_81_1` | J | R | 0.2493 |

  To inspect them yourself:
  ```powershell
  Import-Csv .\reports\test_errors_top.csv | Format-Table -AutoSize
  Import-Csv .\reports\test_per_class_metrics.csv | Sort-Object {[double]$_.f1} | Select-Object -First 10 | Format-Table -AutoSize
  ```

## 4. End-to-End Local Runtime Verification
- `python -m pytest -v`: **2/2 PASSED** on Windows and on a clean Linux clone (2 Jan 2027).
- The eight samples `SIGN-81-001`..`008` on the clean clone: **8/8 correct**, confidence 93.69–96.87%.
- Live browser verification on held-out samples:
  - `SIGN-81-002` (Ground Truth `D`) -> Predicted **`D`** (`96.78%`, **`EXACT MATCH`**).
  - `SIGN-81-003` (Ground Truth `G`) -> Predicted **`G`** (`96.87%`, `4.66 ms` CPU, **`EXACT MATCH`**).

## 5. Honest Scientific Interpretation
The `99.87%` score is valid for the notebook split but is **not evidence of generalization**. `reports/near_duplicate_audit.json` shows that under the same split procedure (simulated), 62.3–64.0% of test images have a near-identical partner in train, and matching 32x32 thumbnails without any model already reaches 91.1–92.5%. The model's gain over that reference is far smaller than the 0.33% majority baseline suggests.

| Question | Status |
| :--- | :--- |
| Score on the notebook split | 99.87% Macro-F1 |
| Score with a group split | **Not yet evaluated** |
| Score on new signers/rooms | **Not yet evaluated** |
| Real webcam and video accuracy | **Not yet evaluated** |
| Confidence calibration | **Not yet evaluated** |
