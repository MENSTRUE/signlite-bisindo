# SignLite BISINDO — Real-Time Indonesian Sign Language Studio (Day 81 / 100)

Real-time **26-class Indonesian Sign Language (BISINDO)** alphabet classifier powered by **ONNX Runtime CPU** (`mobilenet_v3_small`, `5.9 MB`, `1.59 ms` median CPU latency), **FastAPI**, and **React + TypeScript** supporting **Live Webcam Stream**, **Video Upload**, **Image Upload**, and **Local Web Speech TTS**.

## Verified Upstream Dataset Sources
| Source | Role | Upstream URL | Sign System |
| :--- | :--- | :--- | :--- |
| dataset_81_1 | Primary Train/Val/Test | https://www.kaggle.com/datasets/agungmrf/indonesian-sign-language-bisindo | BISINDO (2-hand) |
| dataset_81_2 | Primary Train/Val/Test | https://www.kaggle.com/datasets/meisyavira/abjad-bahasa-isyarat-indonesia-bisindo | BISINDO (2-hand) |
| dataset_81_3 | Secondary Audited Only | https://www.kaggle.com/datasets/mlanangafkaar/datasets-lemlitbang-sibi-alphabets | SIBI (1-hand, excluded from training) |
| dataset_81_4 | Secondary Audited Only | https://www.kaggle.com/datasets/alfarizy29/combined-sibi-dataset | SIBI (1-hand, excluded from training) |

## Benchmark & Audit Summary
* **Zero-Leakage MD5 Deduplication:** 1,514 duplicates removed -> **10,606 unique images** (7,424 train / 1,591 val / 1,591 test, overlap = 0).
* **Validation Comparison:** mobilenet_v3_small (**99.94%**), resnet18_transfer (99.62%), rgb_patch_logreg (74.91%), custom_light_cnn (67.04%), baseline_majority (0.33%).
* **Held-Out Test (1,591 images):** Macro-F1 **99.87%** (95% CI 99.66% - 100.00%), Accuracy **99.87%**, Top-3 Accuracy **100.00%**.
* **ONNX Runtime CPU (opset 17, 5.9 MB):** max_abs_diff = 8.34e-06 (parity_passed = true), Median Latency **1.59 ms** (~629.1 FPS).

## Evaluation Plots
| Dataset Overview | Learning Curves & Val Comparison | Held-Out Test Evaluation |
| :---: | :---: | :---: |
| ![Dataset](assets/plots/01_dataset_overview.png) | ![Curves](assets/plots/02_learning_curves.png) | ![Test](assets/plots/03_test_evaluation.png) |

## Quick Start (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd frontend; npm install; cd ..
.\run_local.ps1
```
