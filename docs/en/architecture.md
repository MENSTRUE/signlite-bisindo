# System Architecture — SignLite BISINDO (Day 81)

## Inference Pipeline Overview
1. **Three Input Modes:** Live Webcam (`WS /ws/live` with HTTP `/api/predict/frame` fallback), Image Upload (`/api/predict/image`), Held-Out Samples (`/api/predict/sample/{id}`), and Video Decoder (`/api/predict/video`).
2. **Chirality-Safe Preprocessing (`backend/app/inference/onnx_engine.py`):** EXIF transpose -> RGB -> optional centered square ROI crop (`76%`) -> `224x224` bilinear resize -> ImageNet normalization with horizontal flip strictly disabled.
3. **ONNX Runtime CPU Execution:** Runs `models/signlite_bisindo.onnx` (`mobilenet_v3_small`, `5.9 MB`, Opset 17) on `CPUExecutionProvider` with `ORT_ENABLE_ALL`.
4. **Deterministic Temporal Smoothing (`backend/app/inference/smoother.py`):** Sliding-window majority buffer (`7` frames, `4` consistent votes, `0.65` confidence floor, `1200 ms` lock cooldown) feeding the spelled transcript and local browser TTS.
