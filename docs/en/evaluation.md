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
| Macro-F1 95% Bootstrap CI | **`0.996646 – 1.000000`** | Narrow interval reflecting strong in-domain consistency |
| Accuracy | **`0.998743` (99.87%)** | 1,589 correct, **2 misclassified** |
| Balanced Accuracy | **`0.998726` (99.87%)** | Macro-averaged recall across 26 classes |
| Top-3 Accuracy | **`1.000000` (100.00%)** | Ground-truth letter always ranked within Top-3 |

## 3. Confusion Matrix & Per-Class Performance
![Confusion Matrix and Per-Letter F1](../../assets/plots/03_test_evaluation.png)

- **Local Audit Artifacts:** Exact per-letter precision, recall, F1, and support reside in `reports/test_per_class_metrics.csv` and render dynamically inside the Studio's **Model & Data Audit** tab.
- **Transparency Note:** Individual row values from `test_per_class_metrics.csv` and the 2 misclassified filenames in `reports/test_errors_top.csv` were saved to CSV rather than printed line-by-line in the Kaggle log. Inspect them locally via PowerShell:
  ```powershell
  Import-Csv .\reports\test_errors_top.csv | Format-Table -AutoSize
  Import-Csv .\reports\test_per_class_metrics.csv | Sort-Object {[double]$_.f1} | Select-Object -First 10 | Format-Table -AutoSize
  ```

## 4. End-to-End Local Runtime Verification
- `python -m pytest -v`: **2/2 PASSED** (`test_health_metadata_and_reports`, `test_predict_sample_and_image_upload`).
- Live browser verification on held-out samples:
  - `SIGN-81-002` (Ground Truth `D`) -> Predicted **`D`** (`96.78%`, **`EXACT MATCH`**).
  - `SIGN-81-003` (Ground Truth `G`) -> Predicted **`G`** (`96.87%`, `4.66 ms` CPU, **`EXACT MATCH`**).

## 5. Honest Scientific Interpretation
The `99.87%` Macro-F1 score confirms strong in-domain discrimination across all 26 letters. However, because upstream sources lack signer-ID metadata and consist mainly of uniform-background close-ups, this metric reflects **in-domain held-out performance** rather than guaranteed accuracy across arbitrary real-world webcam environments.
