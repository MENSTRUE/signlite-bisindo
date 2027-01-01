# Notebooks — Training & Experiment Pipeline

Contains the reproducible Kaggle GPU experiment notebook:
- `day81_signlite_bisindo.ipynb`: Full end-to-end pipeline covering dataset discovery across 4 sources, BISINDO vs SIBI semantic separation, MD5 zero-leakage deduplication (`10,606` unique images), 5-model validation comparison, single held-out test evaluation with 95% bootstrap CI, ONNX Opset 17 CPU export + numerical parity verification, and SHA-256 artifact packaging.

## Execution Environment
- **Platform:** Kaggle Notebook (GPU Tesla T4, Internet ON)
- **Input Dataset:** `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo`
- **Output Archive:** `/kaggle/working/day81_signlite_bisindo_artifacts.zip`
