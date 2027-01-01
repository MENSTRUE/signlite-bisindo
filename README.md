# SignLite BISINDO — Real-Time Indonesian Sign Language Alphabet Studio (Day 81 / 100)

> **100 Days of Projects — Day 81/100** | **Domain:** Computer Vision & Accessibility | **Status:** Research Prototype (Verified ONNX CPU Pipeline + Full-Stack Local Studio)

---

## 1. Project Overview
**SignLite BISINDO** is an end-to-end computer vision system and local full-stack web studio for recognizing the **26-letter Indonesian Sign Language (BISINDO) alphabet (`A–Z`)** in real time on standard CPU hardware via **ONNX Runtime (`opset 17`)**. The project pairs a reproducible, zero-leakage Kaggle GPU training pipeline with a modular **FastAPI** inference service (REST + WebSocket) and a **React + TypeScript** studio supporting Live Webcam streaming, Image Upload & Held-Out Sample verification, Video Decoding, local Web Speech TTS, and an interactive Model & Data Audit dashboard.

## 2. Problem Statement
Deaf and hard-of-hearing communities in Indonesia primarily communicate using **BISINDO** (*Bahasa Isyarat Indonesia*), a natural two-hand sign language distinct from **SIBI** (*Sistem Isyarat Bahasa Indonesia*, a one-hand standardized system). Many public sign-language demos either mix BISINDO and SIBI labels together—corrupting gesture semantics—or rely on heavy GPU-only models that cannot run locally on consumer laptops.

## 3. Objectives and Scope
- **Curate & Audit Semantically Pure Data:** Train exclusively on two-hand BISINDO datasets while auditing one-hand SIBI datasets separately without label contamination.
- **Guarantee Zero Exact-Duplicate Leakage:** Deduplicate images via MD5 hashing prior to stratified train/validation/test splitting.
- **Benchmark Multiple Model Families Fairly:** Compare majority baseline, classical CV, custom CNN, and pretrained transfer-learning backbones strictly on the validation split.
- **Deliver Lightweight CPU Inference:** Export the validation-selected champion to ONNX Runtime CPU with verified numerical parity and sub-5 ms per-frame latency.
- **Provide a Functional Full-Stack Studio:** Connect a real FastAPI ONNX backend to a React/TypeScript frontend with temporal smoothing and local TTS.

## 4. Before–Now–Next
- **Before:** Raw Kaggle BISINDO/SIBI archives contained exact duplicates (1,514 files across primary BISINDO folders) and mixed one-hand/two-hand conventions with no unified CPU serving app.
- **Now:** MD5-deduplicated 26-class BISINDO pipeline (`mobilenet_v3_small` locked at **99.87% Held-Out Macro-F1**, **1.59 ms** median ONNX CPU latency), modular FastAPI (`backend/app/`) with WebSocket streaming + pytest suite, and 4-tab React/TS Studio (`frontend/`).
- **Next:** Integrate a real-time hand/ROI detector (e.g., MediaPipe Hands or lightweight YOLO hand cropper) before the classifier to reduce background domain shift on unseen webcam environments, and expand from static alphabet fingerspelling to dynamic word-level BISINDO gestures.

## 5. Dataset Sources and Provenance
All four upstream Kaggle datasets were curated into `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo` and audited in `reports/auxiliary_sources_audit.json`:

| Source Folder | Role | Upstream Dataset | Sign System | Raw Files Audited |
| :--- | :--- | :--- | :--- | :---: |
| `dataset_81_1` | Primary Train/Val/Test | [Indonesian Sign Language (BISINDO) — Agung Ma'ruf](https://www.kaggle.com/datasets/agungmrf/indonesian-sign-language-bisindo) | BISINDO (2-hand) | 11,470 (26 classes) |
| `dataset_81_2` | Primary Train/Val/Test | [Abjad Bahasa Isyarat Indonesia (BISINDO) — Meisya Vira](https://www.kaggle.com/datasets/meisyavira/abjad-bahasa-isyarat-indonesia-bisindo) | BISINDO (2-hand) | 650 (26 classes) |
| `dataset_81_3` | Secondary Audited Only | [LEMLITBANG SIBI Alphabets (CC BY 4.0)](https://www.kaggle.com/datasets/mlanangafkaar/datasets-lemlitbang-sibi-alphabets) | SIBI (1-hand, excluded) | 1,884 (1,832 A–Z) |
| `dataset_81_4` | Secondary Audited Only | [Combined SIBI Dataset](https://www.kaggle.com/datasets/alfarizy29/combined-sibi-dataset) | SIBI (1-hand, excluded) | 2,363 (26 classes) |

No raw datasets are committed to this repository (see `reports/dataset_audit.json`).

## 6. Dataset Audit
- **Raw Primary BISINDO Images:** `12,120` images across all 26 alphabet classes (`A–Z`).
- **Corrupt / Unreadable Images Dropped:** `0`.
- **Exact MD5 Duplicates Removed:** `1,514`.
- **Final Unique Primary BISINDO Dataset:** **`10,606` unique images** (`reports/leakage_audit.json`).
- **Secondary SIBI Audited (Excluded from BISINDO Training):** `4,195` A–Z labeled images kept strictly out of training/evaluation to preserve two-hand BISINDO label semantics.

## 7. Label and Class Definitions
- **Task:** 26-class single-label image classification (`A` through `Z`, index `0` to `25` in alphabetical order).
- **Order Lock:** Preserved identically across PyTorch training, ONNX export, `models/model_metadata.json`, `models/gesture_policy.json`, and FastAPI inference.

## 8. Data Split
Stratified **70% / 15% / 15%** split (`SEED = 42`) applied **after** MD5 deduplication (`reports/split_summary.csv`):

| Split | Images | Proportion | Cross-Split MD5 Overlap |
| :--- | :---: | :---: | :---: |
| Train | 7,424 | 70.0% | 0 |
| Validation | 1,591 | 15.0% | 0 |
| Held-Out Test | 1,591 | 15.0% | 0 |
| **Total Unique** | **10,606** | **100.0%** | **0 (`verified_disjoint: true`)** |

## 9. Leakage Prevention and Limitations
- **What Is Prevented:** Exact byte-level duplicate leakage is completely eliminated (`cross_split_md5_overlap = 0`), and validation selection is strictly separated from held-out test evaluation (tested once).
- **Honest Limitation (Near-Duplicate / Session Leakage):** Upstream BISINDO datasets do not provide signer-ID or recording-session metadata and contain sequential video frames captured under similar lighting and backgrounds. Consequently, visually near-identical adjacent frames can appear across splits—evidenced by the simple 16x16 classical baseline (`rgb_patch_logreg`) reaching 74.91% Val Macro-F1. Held-out test metrics therefore reflect in-domain performance rather than guaranteed cross-room webcam accuracy.

## 10. Methodology and Model Architecture
- **Preprocessing:** EXIF orientation transpose -> RGB conversion -> resize `224x224` -> ImageNet normalization (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`).
- **Chirality-Safe Augmentation:** `RandomResizedCrop(scale=0.78–1.0)`, `RandomRotation(±12°)`, and `ColorJitter`. **`RandomHorizontalFlip` is explicitly disabled** because two-hand BISINDO gestures are left/right chirality-sensitive.
- **Loss & Optimization:** Inverse-frequency class-weighted Cross-Entropy with `label_smoothing=0.05`, `AdamW`, cosine annealing LR schedule, and mixed-precision training (AMP) on Kaggle Tesla T4 GPU.
- **Champion Architecture:** `mobilenet_v3_small` (pretrained ImageNet backbone with 26-class linear head), exported to **ONNX Opset 17** (`5.9 MB`).
- **Deterministic Post-Processing Policy (`models/gesture_policy.json`):** Separated cleanly from ML weights; implements a sliding-window majority vote (`window_frames=7`, `min_consistent_votes=4`, `confidence_floor=0.65`, `cooldown=1200ms`) plus Indonesian/English TTS phrasing.

## 11. Experiment Design
Five models spanning trivial, classical CV, from-scratch CNN, and pretrained transfer-learning families were benchmarked on the exact same 1,591-image validation split (`reports/validation_comparison.csv`):

| Rank | Model | Family | Val Macro-F1 | Val Accuracy | Val Balanced Acc |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | **`mobilenet_v3_small` (Champion)** | Transfer Learning | **99.94%** (`0.999363`) | **99.94%** (`0.999371`) | **99.93%** (`0.999337`) |
| 2 | `resnet18_transfer` | Transfer Learning | 99.62% (`0.996247`) | 99.62% (`0.996229`) | 99.63% (`0.996276`) |
| 3 | `rgb_patch_logreg` | Classical CV (16x16 RGB + Hist) | 74.91% (`0.749075`) | 74.92% (`0.749214`) | 74.87% (`0.748707`) |
| 4 | `custom_light_cnn` | Custom 4-Block CNN (Scratch) | 67.04% (`0.670375`) | 66.81% (`0.668133`) | 66.72% (`0.667246`) |
| 5 | `baseline_majority` | Trivial Majority Baseline | 0.33% (`0.003286`) | 4.46% (`0.044626`) | 3.85% (`0.038462`) |

## 12. Champion Selection Logic
Champion selection was locked strictly on **Validation Macro-F1** (tie-breaker: Validation Accuracy) among trainable deep models (`reports/validation_selection.json`). `mobilenet_v3_small` outperformed `resnet18_transfer` on validation Macro-F1 (`0.9994` vs `0.9962`) while being roughly 7x smaller and significantly faster on CPU, making it the optimal choice for real-time webcam inference.

## 13. Held-Out Metrics
Evaluated **once** on the 1,591 unseen held-out test images (`reports/test_metrics.json`, `reports/onnx_validation.json`):

| Evaluation Dimension | Metric | Verified Value |
| :--- | :--- | :---: |
| **Held-Out Classification** (`n = 1,591`) | Macro-F1 (95% Bootstrap CI, 300 resamples) | **99.87%** (`99.66% – 100.00%`) |
| **Held-Out Classification** | Accuracy | **99.87%** (`0.998743`) |
| **Held-Out Classification** | Balanced Accuracy | **99.87%** (`0.998726`) |
| **Held-Out Classification** | Top-3 Accuracy | **100.00%** (`1.000000`) |
| **ONNX CPU Export** (`opset 17`, `5.9 MB`) | Numerical Parity vs PyTorch (`max_abs_diff`) | **`8.34e-06`** (`parity_passed: true`) |
| **ONNX CPU Runtime** | Median / p95 Single-Frame Latency | **`1.59 ms`** / **`1.77 ms`** (`~629.1 FPS`) |

| Dataset Overview | Learning Curves & Val Comparison | Held-Out Test Evaluation |
| :---: | :---: | :---: |
| ![Dataset Overview](assets/plots/01_dataset_overview.png) | ![Learning Curves](assets/plots/02_learning_curves.png) | ![Test Evaluation](assets/plots/03_test_evaluation.png) |

## 14. Results Interpretation
- Pretrained ImageNet representations (`mobilenet_v3_small` and `resnet18_transfer`) dramatically outperform from-scratch CNN (`67.04%`) and classical pixel histograms (`74.91%`), misclassifying only 2 of 1,591 held-out images.
- Numerical discrepancy between PyTorch FP32 and ONNX Runtime CPU (`8.34e-06`) is well below the `1e-4` threshold, confirming identical runtime predictions without requiring PyTorch in production.

## 15. Known Limitations
1. **Live Webcam Domain Shift:** Training images are predominantly tight close-ups of hands against uniform backgrounds. Full-frame laptop webcam scenes with complex backgrounds, varying skin tones, or low lighting experience noticeably lower raw accuracy than the 99.87% held-out benchmark.
2. **Static Alphabet Only:** Covers static BISINDO fingerspelling (`A–Z`), not dynamic word-level signing or continuous sentence grammar.
3. **No Dedicated Hand Detector Yet:** The current pipeline relies on a centered ROI guide box (`76%` square crop) rather than an automatic hand-localization stage.
4. **SIBI Not Supported:** One-hand SIBI signs will not classify accurately because SIBI datasets were intentionally excluded.

## 16. Claim Boundaries
- **Verified:** Zero exact MD5 cross-split overlap, 99.87% held-out test Macro-F1, ONNX CPU parity (`8.34e-06`), FastAPI pytest suite (`test_api.py`), and live local full-stack execution on held-out samples.
- **Not Claimed:** This is an educational/portfolio **research prototype**, not a certified assistive communication device or production-grade cross-environment sign translator. Real-world webcam accuracy in unseen rooms is NOT claimed to be 99.87%.

## 17. Repository Structure
```text
signlite-bisindo/
├── README.md
├── AGENTS.md
├── LICENSE
├── .gitignore
├── .env.example
├── notebooks/
│   ├── README.md
│   └── day81_signlite_bisindo.ipynb
├── models/
│   ├── README.md
│   ├── signlite_bisindo.onnx
│   ├── model_metadata.json
│   ├── gesture_policy.json
│   ├── sample_signs.json
│   └── sample_images/
├── reports/
│   ├── README.md
│   └── (*.json, *.csv experiment & audit artifacts)
├── assets/
│   ├── README.md
│   ├── plots/
│   ├── examples/
│   ├── screenshots/
│   └── diagrams/
├── backend/
│   ├── README.md
│   ├── AGENTS.md
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── inference/
│   │   ├── schemas/
│   │   └── services/
│   └── tests/
├── frontend/
│   ├── README.md
│   ├── AGENTS.md
│   ├── package.json
│   ├── public/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── hooks/
│       ├── services/
│       ├── types/
│       └── styles/
├── docs/
│   ├── README.md
│   ├── id/
│   └── en/
└── scripts/
    ├── README.md
    └── run_local.ps1
```

## 18. Requirements and Setup
- **Python:** 3.10+ (verified on Python 3.11.9 Windows x64)
- **Node.js:** 18+ with npm
- **Hardware:** CPU only for inference (no GPU required locally); GPU T4/P100 recommended only for retraining on Kaggle.

```powershell
# 1. Backend virtual environment & dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backendequirements.txt

# 2. Frontend dependencies
Set-Location frontend
npm install
Set-Location ..
```

## 19. How to Run
Use the helper script in `scripts/run_local.ps1` to open both FastAPI (`:8000`) and Vite (`:5173`):

```powershell
.\scriptsun_local.ps1
```

Or start manually in two PowerShell terminals:

```powershell
# Terminal 1 — Backend API (:8000)
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Terminal 2 — Frontend Studio (:5173)
Set-Location frontend
npm run dev
```

Open **`http://localhost:5173/`** in Chrome or Edge. API docs are available at **`http://127.0.0.1:8000/docs`**.

## 20. Reproducibility
- Global seed locked (`SEED = 42`) across Python `random`, NumPy, PyTorch, and `train_test_split`, with `cudnn.deterministic = True`.
- All exported files are checksummed in `reports/artifact_manifest.json` (SHA-256).
- Re-running `notebooks/day81_signlite_bisindo.ipynb` on Kaggle GPU T4 with input `loliwibu/day-81-dataset` reproduces the full training, audit, and ONNX export pipeline.

## 21. Testing and Validation
```powershell
# Backend API & ONNX inference unit tests
.\.venv\Scripts\Activate.ps1
python -m pytest -v

# Frontend strict TypeScript check & production bundle build
Set-Location frontend
npm run build
```

## 22. Deployment Guidance
- **Backend:** Serve `backend.app.main:app` behind a reverse proxy (Nginx/Caddy) with `uvicorn` or `gunicorn -k uvicorn.workers.UvicornWorker`. Set `CORS_ORIGINS` via environment variables (see `.env.example`).
- **Frontend:** Build static assets via `npm run build` (`frontend/dist/`) and serve from the reverse proxy or CDN, routing `/api`, `/ws`, `/samples`, and `/plots` to FastAPI.
- **HTTPS Requirement:** Browsers restrict `navigator.mediaDevices.getUserMedia` (Live Webcam) to `localhost` or valid **HTTPS** origins.

## 23. Security and Privacy
- **Local-First Processing:** Webcam frames, uploaded images, and uploaded videos never leave the local machine/server.
- **No Persistent User Media Storage:** Video uploads are written to an OS temporary file and explicitly unlinked inside a `finally` block immediately after analysis.
- **Input Validation:** File uploads and base64 payloads are strictly validated through Pillow/OpenCV and Pydantic v2 schemas (`backend/app/schemas/prediction.py`).

## 24. Troubleshooting
- **`API OFFLINE (:8000)` badge in UI:** Ensure `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000` is running without errors in the backend terminal.
- **Camera permission denied:** Verify browser camera permissions and ensure no other app (Zoom/OBS) holds exclusive camera lock.
- **Unstable live webcam predictions:** Keep both hands close to the camera inside the dashed emerald ROI box against a plain, well-lit background, and raise the **Confidence Floor** slider to `70%–80%`.

## 25. FAQ
- **Why was SIBI excluded from training?** BISINDO (2-hand) and SIBI (1-hand) map the same alphabet letters to visually different gestures. Mixing them degrades model accuracy and semantic clarity.
- **Why are `.pt` checkpoints ignored by Git?** PyTorch checkpoints are large training artifacts; only the verified `5.9 MB` ONNX CPU model (`models/signlite_bisindo.onnx`) is needed for deployment.
- **Does TTS require internet?** No—it uses the browser's built-in local `window.speechSynthesis` API.

## 26. Roadmap
- [ ] Add MediaPipe Hands / lightweight YOLO hand-cropper stage before `mobilenet_v3_small` to close the webcam domain gap.
- [ ] Collect multi-room, multi-signer BISINDO evaluation clips with explicit signer-ID group splitting.
- [ ] Add INT8 dynamic quantization benchmark for edge devices (Raspberry Pi / Android ONNX Runtime).

## 27. License and Dataset/Model Attribution
- **Code License:** MIT License (`LICENSE`).
- **Pretrained Backbone:** `MobileNetV3-Small` ImageNet weights via `torchvision` (BSD-3-Clause).
- **Datasets:** Attributed to their respective Kaggle authors (Agung Ma'ruf, Meisya Vira, LEMLITBANG CC BY 4.0, Alfarizy29) listed in Section 5.

## 28. References
1. Howard, A., et al. (2019). *Searching for MobileNetV3*. ICCV 2019.
2. ONNX Runtime Developers (2021). *ONNX Runtime: cross-platform, high performance ML inferencing and training accelerator*.
3. Agung Ma'ruf. *Indonesian Sign Language (BISINDO) Dataset*. Kaggle.
4. Meisya Vira. *Abjad Bahasa Isyarat Indonesia (BISINDO)*. Kaggle.
