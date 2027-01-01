# Model Card — SignLite BISINDO (`mobilenet_v3_small` ONNX CPU)

## 1. Model Details
- **Artifact:** `models/signlite_bisindo.onnx` (`mobilenet_v3_small`, 26-class BISINDO alphabet classifier)
- **Version:** v1.0 (Day 81 / 100 Days of Projects)
- **Format & Runtime:** ONNX IR v8, Opset 17 (`5.9 MB`), executed on ONNX Runtime `CPUExecutionProvider`
- **Training Lineage:** Fine-tuned from `torchvision.models.mobilenet_v3_small` ImageNet weights via [`../../notebooks/day81_signlite_bisindo.ipynb`](../../notebooks/day81_signlite_bisindo.ipynb)
- **SHA-256 Checksum:** `87b7cf99a2821bc125af32f6ecc565f04b09ffbb826c37256c0f4df5c973409d` (`6,187,648` bytes)
- **Hosting:** In Git (`models/signlite_bisindo.onnx`). `.pt` checkpoints: local disk and artifact ZIP only; see [`../registri/REGISTRI_MODEL.csv`](../registri/REGISTRI_MODEL.csv).
- **License:** MIT code; BSD-3-Clause `torchvision`. License status of the trained weights is **unverified** because both primary dataset licenses are unverified.

## 2. Intended Use & Restrictions
- **Intended Use:** Educational research prototype and interactive local demo for static 26-letter BISINDO fingerspelling recognition on CPU hardware.
- **Out-of-Scope / Restricted Uses:** Not certified for clinical, medical, emergency, or formal accessibility assessment; does not translate continuous dynamic BISINDO sentences or one-hand SIBI signs.

## 3. Input & Output Contracts
- **Input:** `image` tensor `[batch, 3, 224, 224]` `float32`, RGB, ImageNet-normalized (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`), **no horizontal flip**.
- **Output:** `logits` tensor `[batch, 26]` `float32` mapped alphabetically to `A–Z`. Softmax probabilities, Top-1/Top-2 margin, and normalized entropy are computed in `backend/app/inference/onnx_engine.py`.

## 4. Training & Evaluation Data
- **Primary Pool:** `10,606` unique BISINDO images (`12,120` raw minus `1,514` exact MD5 duplicates) from `dataset_81_1` and `dataset_81_2`.
- **Excluded Pool:** `4,195` SIBI images (`dataset_81_3`, `dataset_81_4`) audited separately and excluded.
- **Split:** `7,424` train / `1,591` val / `1,591` test, 0 MD5 overlap. **Not near-duplicate free**: 62.3–64.0% of test images have a train partner in simulated splits ([`limitations.md`](limitations.md)).

## 5. Performance & Export Parity
| Metric | Split / Environment | Verified Value |
| :--- | :--- | :---: |
| Macro-F1 | Validation (`n = 1,591`) | **99.94%** (`0.999363`) |
| Macro-F1 (95% Bootstrap CI) | Held-Out Test (`n = 1,591`) | **99.87%** (`99.66% – 100.00%`) |
| Accuracy / Balanced Accuracy | Held-Out Test (`n = 1,591`) | **99.87%** / **99.87%** |
| Top-3 Accuracy | Held-Out Test (`n = 1,591`) | **100.00%** |
| PyTorch Parity (`max_abs_diff`) | ONNX CPU (32 samples) | **`8.34e-06`** (`parity_passed: true`) |
| Median / p95 Latency | Kaggle CPU (50 runs) | **`1.59 ms`** / **`1.769 ms`** (`~629.1 FPS`, inference only) |
| Single laptop request | Application screenshot | `72.75 ms` |
| Local Warm-Up Latency | Windows Python 3.11.9 CPU | **`2.034 ms`** |

## 6. Bias, Safety & Limitations
- **Optimistic Score:** All metrics above are in-domain and affected by near-duplicates. Accuracy on new backgrounds, cameras, and signers has not been evaluated.
- **Signer Representation:** Signer diversity (skin tone, lighting, clothing, camera angle) is bounded by the two public Kaggle BISINDO sources.
- **Uncalibrated Confidence:** Softmax scores have not undergone post-hoc temperature scaling and may remain overconfident on out-of-distribution inputs.

## 7. Running Inference Without Retraining
The model is in Git. Clone the repository, install `backend/requirements.txt`, and run `.\scripts\run_local.ps1`, or use the standalone Python recipe in [`../../models/README.md`](../../models/README.md) (tested 2 Jan 2027: `Prediksi: A (96.39%)`). Check the hash:

```powershell
(Get-FileHash .\models\signlite_bisindo.onnx -Algorithm SHA256).Hash.ToLower()
```
