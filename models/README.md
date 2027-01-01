# Models — Registry Artefak & Resep Inferensi (`models/`)

Direktori ini menyimpan model ONNX terverifikasi, metadata provenansi, kebijakan *post-processing* deterministik, serta 8 sampel uji *held-out*.

## Inventaris Artefak Model
| File | Ukuran / Format | Status di Git | Peran |
| :--- | :--- | :--- | :--- |
| `signlite_bisindo.onnx` | `5,9 MB` · ONNX IR v8, Opset 17 | **Terkomit (Siap Pakai)** | Model champion `mobilenet_v3_small` untuk inferensi CPU produksi |
| `model_metadata.json` | JSON | **Terkomit** | Urutan kelas `A–Z`, parameter ImageNet, metrik validasi/test, tautan dataset hulu |
| `gesture_policy.json` | JSON (v1.0) | **Terkomit** | Aturan *temporal smoothing* (7 frame, >=4 suara, floor 0,65, cooldown 1200 ms) & template TTS |
| `sample_signs.json` | JSON | **Terkomit** | Manifest 8 sampel uji *held-out* (`SIGN-81-001` s/d `SIGN-81-008`) |
| `sample_images/*.jpg` | 8 JPEG (`320x320`) | **Terkomit** | Gambar asli uji *held-out* untuk verifikasi 1-klik di Studio UI |
| `mobilenet_v3_small.pt`, `resnet18_transfer.pt`, `custom_light_cnn.pt` | PyTorch `state_dict` | **Di-ignore (`.gitignore`)** | Checkpoint training; lokal dan di ZIP artefak (`52,46 MB`), hash cocok dengan manifest |

## Kontrak Input / Output & Preprocessing
- **Input Tensor:** Nama `image`, shape `[batch, 3, 224, 224]`, tipe `float32`.
- **Urutan Preprocessing Wajib:**
  1. `ImageOps.exif_transpose(im).convert("RGB")`
  2. *(Opsional untuk Live Webcam)* Center square ROI crop `76%` dari sisi terpendek.
  3. Resize bilinear ke `224 x 224` (**dilarang *horizontal flip***).
  4. Skala piksel `[0.0, 1.0]`, lalu normalisasi kanal RGB: `mean = [0.485, 0.456, 0.406]`, `std = [0.229, 0.224, 0.225]`.
  5. Transpose `HWC -> NCHW` (`float32` contiguous).
- **Output Tensor:** Nama `logits`, shape `[batch, 26]`, tipe `float32`.
- **Pemetaan Kelas:** Indeks `0..25` -> huruf `A..Z` berurutan alfabetis (verifikasi selalu dari `model_metadata.json`).

## Ringkasan Validasi ONNX CPU
- **Parity vs PyTorch (32 sampel test):** `max_abs_diff = 8.344650268554688e-06` (`parity_passed: true`, ambang `< 1e-4`).
- **Latensi CPU (Kaggle, 50 run):** Median **`1,59 ms`**, p95 **`1,769 ms`**, estimasi **`629,1 FPS`** (inferensi saja).
- **Latensi Lokal (Windows Python 3.11.9, ORT 1.32.0):** Warm-up **`2,034 ms`** (teramati pada `/api/health`).

## Cara Menjalankan Inferensi Tanpa Training Ulang (Standalone Python)
```python
import json, numpy as np, onnxruntime as ort
from PIL import Image, ImageOps

meta = json.load(open("models/model_metadata.json", encoding="utf-8"))
classes = meta["classes"]
mean = np.array(meta["imagenet_mean"], dtype=np.float32).reshape(1, 1, 3)
std = np.array(meta["imagenet_std"], dtype=np.float32).reshape(1, 1, 3)

im = ImageOps.exif_transpose(Image.open("models/sample_images/sample_01_A.jpg")).convert("RGB")
arr = (np.asarray(im.resize((224, 224)), dtype=np.float32) / 255.0 - mean) / std
x = np.ascontiguousarray(np.transpose(arr, (2, 0, 1))[None, ...], dtype=np.float32)

sess = ort.InferenceSession("models/signlite_bisindo.onnx", providers=["CPUExecutionProvider"])
logits = sess.run(["logits"], {"image": x})[0][0]
probs = np.exp(logits - logits.max()); probs /= probs.sum()
idx = int(np.argmax(probs))
print(f"Prediksi: {classes[idx]} ({probs[idx]*100:.2f}%)")
```

## Cara Mendapatkan Ulang Model
- **ONNX Produksi (`signlite_bisindo.onnx`):** Sudah tersedia langsung saat `git clone https://github.com/MENSTRUE/signlite-bisindo.git`.
- **Checkpoint `.pt` Mentah:** Ambil dari `day81_signlite_bisindo_artifacts.zip` lokal. Tidak ada tautan unduhan publik yang terverifikasi. Langkahnya di [`../docs/id/reproducibility.md`](../docs/id/reproducibility.md).
- **Verifikasi Checksum (SHA-256):**

| File | Byte | SHA-256 |
| :--- | :---: | :--- |
| `signlite_bisindo.onnx` | 6.187.648 | `87b7cf99a2821bc125af32f6ecc565f04b09ffbb826c37256c0f4df5c973409d` |
| `mobilenet_v3_small.pt` | 6.301.973 | `0923f4973ef826bbee113b74c633fc8ebf27f0c4fe4fdb83767f2190afe2cda3` |
| `resnet18_transfer.pt` | 44.835.659 | `9d50a4d854243800129de750b5f458f7ed61217534d68df2ab43efacecd97f25` |
| `custom_light_cnn.pt` | 1.594.741 | `23c0ec33b40565e30b1fd4f4326c4ea05e05174df9aac19e44b1feb47df1c696` |

Metrik dan batasannya ada di [Model Card](../docs/id/model_card.md). File `.pt` hanya boleh dimuat dari sumber tepercaya.
