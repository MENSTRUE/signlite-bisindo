# Research & Engineering Methodology — SignLite BISINDO

## 1. End-to-End Experimental Pipeline
1. **Source Audit & Semantic Filtering:** Inspect all 4 upstream folders and isolate two-hand BISINDO from one-hand SIBI.
2. **Integrity Verification & MD5 Deduplication:** Validate every image with `PIL.Image.verify()` and drop byte-level duplicates. This step does not catch flipped/rotated versions; see [`limitations.md`](limitations.md).
3. **Stratified 70/15/15 Split:** Preserve class balance across all 26 letters (`7,424 train / 1,591 val / 1,591 test`, `SEED = 42`, `assert cross_split_md5_overlap == 0`).
4. **Multi-Family Benchmarking:** Evaluate majority baseline, classical CV, from-scratch CNN, and pretrained transfer-learning backbones on the identical validation split.
5. **Champion Lock & Single Held-Out Evaluation:** Lock the champion strictly on Validation Macro-F1, then run one final held-out test evaluation with 95% bootstrap confidence intervals.
6. **ONNX CPU Export & Policy Separation:** Export to Opset 17, verify PyTorch numerical parity (`< 1e-4`), and decouple deterministic temporal smoothing into `models/gesture_policy.json`.

## 2. Preprocessing & Augmentation
- **EXIF Normalization:** `ImageOps.exif_transpose(im).convert("RGB")` prevents rotated mobile captures from corrupting orientation.
- **Resize & Normalization:** Bilinear resize to `224x224` followed by ImageNet normalization (`mean = [0.485, 0.456, 0.406]`, `std = [0.229, 0.224, 0.225]`).
- **Training Augmentations:**
  - `RandomResizedCrop(224, scale=(0.78, 1.0), ratio=(0.85, 1.15))`
  - `RandomRotation(degrees=12)`
  - `ColorJitter(brightness=0.25, contrast=0.25, saturation=0.20, hue=0.04)`
- **No `RandomHorizontalFlip`, but the Source Data Is Already Mirrored:** The notebook disables flipping because dominant-hand placement was considered meaningful. The 2 January 2027 audit found 3,061 unique `flip*` files in `dataset_81_1`, 99.64% of them mirrors of another file, so the assumption is **not actually enforced** in the training data. Webcam inference still does not mirror its input (`mirror_model_input: false`).

## 3. Model Architecture & Training Objective
- **Loss Function:** Inverse-frequency class-weighted Cross-Entropy (`N / (26 * count_c)`) with `label_smoothing = 0.05`.
- **Champion Backbone (`mobilenet_v3_small`):** Lightweight depthwise-separable convolutional network with Squeeze-and-Excitation blocks and `Hardswish` activations, tailored for low-latency CPU inference (`1.59 ms` median) with a 26-class linear classifier head.
- **Optimization:** `AdamW` (`weight_decay = 1e-4`), `CosineAnnealingLR`, batch size `64`, and Automatic Mixed Precision (AMP) on Kaggle Tesla T4 GPU.

## 4. Decoupled Deterministic Post-Processing Policy
`models/signlite_bisindo.onnx` outputs raw per-frame 26-class logits. Sequential stabilization is cleanly separated in `models/gesture_policy.json` and `backend/app/inference/smoother.py`:
- **Sliding Window:** Last `7` frames.
- **Confidence Floor:** Frames scoring below `0.65` do not cast a vote.
- **Letter Locking:** Requires at least `4` consistent votes and a `1200 ms` cooldown before appending to the spelled transcript and triggering local Web Speech TTS.
