# Experiment Log & Model Comparison — SignLite BISINDO

All experiments were executed with `SEED = 42` on the identical 26-class validation split (`n = 1,591`).

## 1. Experiment Configuration Matrix
| Model | Family | Pretrained | Epochs | Learning Rate | Architecture / Feature Summary |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `baseline_majority` | Trivial | No | — | — | Always predicts the majority training class |
| `rgb_patch_logreg` | Classical CV | No | max_iter=300 | — | 16x16 RGB + 3x16-bin color histogram + StandardScaler + LogReg (`C=0.5`, 4,000 train subset) |
| `custom_light_cnn` | Custom CNN | No | 12 | `1.5e-3` | 4 Conv-BN-SiLU blocks (`32->64->128->256`) + AdaptiveAvgPool + Dropout `0.30` |
| `mobilenet_v3_small` | Transfer Learning | Yes (ImageNet) | 12 | `8e-4` | Pretrained backbone + 26-class linear head |
| `resnet18_transfer` | Transfer Learning | Yes (ImageNet) | 10 | `4e-4` | Pretrained backbone + `Dropout(0.25) -> Linear(26)` |

## 2. Validation Benchmark (`n = 1,591`)
Source: `reports/validation_comparison.csv`

| Rank | Model | Val Macro-F1 | Val Accuracy | Val Balanced Acc |
| :---: | :--- | :---: | :---: | :---: |
| 1 | **`mobilenet_v3_small` (Champion)** | **99.94%** (`0.999363`) | **99.94%** (`0.999371`) | **99.93%** (`0.999337`) |
| 2 | `resnet18_transfer` | 99.62% (`0.996247`) | 99.62% (`0.996229`) | 99.63% (`0.996276`) |
| 3 | `rgb_patch_logreg` | 74.91% (`0.749075`) | 74.92% (`0.749214`) | 74.87% (`0.748707`) |
| 4 | `custom_light_cnn` | 67.04% (`0.670375`) | 66.81% (`0.668133`) | 66.72% (`0.667246`) |
| 5 | `baseline_majority` | 0.33% (`0.003286`) | 4.46% (`0.044626`) | 3.85% (`0.038462`) |

## 3. Verified Training Dynamics
- **`mobilenet_v3_small`:** Reached `val_f1 = 0.9534` (`loss = 0.9274`) at Epoch 1, `0.9962` at Epoch 3, `0.9987` at Epoch 8, and peaked at **`0.9994`** across Epochs 10–12 (`loss = 0.3589`).
- **`resnet18_transfer`:** Started at `val_f1 = 0.9683` (Epoch 1), peaked at **`0.9962`** (Epochs 6–7), and settled at `0.9949` in Epochs 8–10 (best checkpoint automatically restored).
- **`custom_light_cnn`:** Trained from scratch, progressing from `val_f1 = 0.1318` (Epoch 1) to **`0.6704`** (Epoch 12, `loss = 1.8994`), confirming the strong benefit of ImageNet transfer learning at this dataset scale.

![Learning Curves & Validation Comparison](../../assets/plots/02_learning_curves.png)

## 4. Champion Selection Rationale
1. **Top Validation Macro-F1:** `mobilenet_v3_small` surpassed `resnet18_transfer` by +0.31% Macro-F1.
2. **CPU Deployment Efficiency:** Exported ONNX footprint is only `5.9 MB` (~7x smaller than `resnet18`) with `1.59 ms` median CPU latency, ideal for real-time WebSocket streaming.
3. **Diagnostic Value of the Classical Baseline:** `rgb_patch_logreg` reaching `74.91%` at 16x16 was an early sign of image similarity. The follow-up audit confirms it: a model-free 32x32 nearest neighbour reaches 91.1–92.5% on simulated splits (`reports/near_duplicate_audit.json`). Differences between models above 99% therefore carry little meaning, and the champion ranking should be re-tested with a group split.
