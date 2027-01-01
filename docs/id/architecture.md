# Arsitektur Sistem — SignLite BISINDO (Day 81)

## Ringkasan Alur Inferensi
1. **Input (3 Mode):** Live Webcam (`WS /ws/live` atau fallback HTTP `/api/predict/frame`), Upload Foto (`/api/predict/image`), Sampel Held-Out (`/api/predict/sample/{id}`), dan Upload Video (`/api/predict/video`).
2. **Preprocessing Chirality-Safe (`backend/app/inference/onnx_engine.py`):** Transpose EXIF -> RGB -> opsional center ROI crop (`76%`) -> resize `224x224` -> normalisasi ImageNet tanpa *horizontal flip*.
3. **ONNX Runtime CPU:** Menjalankan `models/signlite_bisindo.onnx` (`mobilenet_v3_small`, `5.9 MB`, Opset 17) dengan `CPUExecutionProvider` dan optimasi graf penuh (`ORT_ENABLE_ALL`).
4. **Post-Processing Deterministik (`backend/app/inference/smoother.py`):** Sliding window majority voting (`7 frame`, minimal `4 suara`, ambang kepercayaan `0.65`, cooldown `1200 ms`) untuk mengunci huruf ke transkrip dan membacakannya melalui Web Speech API lokal.
