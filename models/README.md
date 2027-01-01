# Models — Verified Inference Artifacts

Contains production CPU inference artifacts exported from `notebooks/day81_signlite_bisindo.ipynb`:
- `signlite_bisindo.onnx` (`5.9 MB`, IR v8, Opset 17): Champion `mobilenet_v3_small` classifier (`input: [batch, 3, 224, 224] float32`, `output: [batch, 26] logits`). Verified parity vs PyTorch: `max_abs_diff = 8.34e-06` (`parity_passed: true`), median CPU latency `1.59 ms` (~629.1 FPS).
- `model_metadata.json`: Complete model provenance, class ordering (`A–Z`), ImageNet normalization parameters, validation/test metrics, and upstream source links.
- `gesture_policy.json`: Deterministic temporal majority smoothing and TTS policy cleanly separated from model weights.
- `sample_signs.json` & `sample_images/`: 8 held-out test images used for 1-click verification in the Studio UI.

> **Note:** Raw PyTorch `.pt` training checkpoints are excluded via `.gitignore` to keep the Git repository lightweight.
