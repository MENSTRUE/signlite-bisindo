# Model Card — SignLite BISINDO (`mobilenet_v3_small` ONNX CPU)

## 1. Detail Model
- **Nama Model:** `signlite_bisindo.onnx` (`mobilenet_v3_small` fine-tuned 26 kelas BISINDO)
- **Versi:** v1.0 (Day 81 / 100 Days of Projects)
- **Format & Runtime:** ONNX IR v8, Opset 17 (`5,9 MB`), dijalankan via ONNX Runtime `CPUExecutionProvider`
- **Asal Checkpoint:** Dilatih dari bobot pretrained ImageNet `torchvision.models.mobilenet_v3_small` menggunakan [`../../notebooks/day81_signlite_bisindo.ipynb`](../../notebooks/day81_signlite_bisindo.ipynb)
- **Checksum SHA-256:** `87b7cf99a2821bc125af32f6ecc565f04b09ffbb826c37256c0f4df5c973409d` (`6.187.648` byte)
- **Hosting:** Di Git (`models/signlite_bisindo.onnx`). Checkpoint `.pt`: lokal dan ZIP artefak saja; lihat [`../registri/REGISTRI_MODEL.csv`](../registri/REGISTRI_MODEL.csv).
- **Lisensi:** Kode MIT; `torchvision` BSD-3-Clause. Status lisensi bobot hasil latih **belum terverifikasi** karena lisensi kedua dataset primer belum terverifikasi.

## 2. Tujuan Penggunaan (Intended Use)
- **Penggunaan yang Dimaksud:** Prototipe riset dan alat bantu edukasi interaktif untuk pengenalan ejaan jari abjad BISINDO statis (`A–Z`) pada perangkat CPU lokal.
- **Penggunaan yang Dilarang (Out-of-Scope):** Tidak boleh digunakan sebagai perangkat komunikasi medis/darurat tersertifikasi, sistem penilaian resmi ujian bahasa isyarat, atau penerjemah kalimat BISINDO berkelanjutan.

## 3. Kontrak Input & Output
- **Input:** Tensor `image` `[batch, 3, 224, 224]` `float32`, RGB, normalisasi ImageNet (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`), **tanpa horizontal flip**.
- **Output:** Tensor `logits` `[batch, 26]` `float32` sesuai urutan `A–Z`. Softmax, margin Top-1/Top-2, dan entropi ternormalisasi dihitung di `backend/app/inference/onnx_engine.py`.

## 4. Data Pelatihan & Evaluasi
- **Data Primer:** `10,606` gambar BISINDO unik (dari `12,120` mentah setelah hapus `1,514` duplikat MD5) berasal dari `dataset_81_1` dan `dataset_81_2`.
- **Data Dikecualikan:** `4,195` gambar SIBI (`dataset_81_3`, `dataset_81_4`) dikeluarkan sepenuhnya.
- **Split:** `7.424` train / `1.591` val / `1.591` test, 0 overlap MD5. **Tidak bebas near-duplicate**: 62,3–64,0% gambar test punya kembaran di train pada split simulasi ([`limitations.md`](limitations.md)).

## 5. Performa & Validasi Export
| Metrik | Split / Lingkungan | Nilai Terverifikasi |
| :--- | :--- | :---: |
| Macro-F1 | Validation (`n = 1,591`) | **99,94%** (`0.999363`) |
| Macro-F1 (95% Bootstrap CI) | Held-Out Test (`n = 1,591`) | **99,87%** (`99,66% – 100,00%`) |
| Accuracy / Balanced Accuracy | Held-Out Test (`n = 1,591`) | **99,87%** / **99,87%** |
| Top-3 Accuracy | Held-Out Test (`n = 1,591`) | **100,00%** |
| Parity vs PyTorch (`max_abs_diff`) | ONNX CPU (32 sampel) | **`8,34e-06`** (`parity_passed: true`) |
| Latensi Median / p95 | ONNX CPU Kaggle (50 run) | **`1,59 ms`** / **`1,769 ms`** (`~629,1 FPS`, hanya inferensi) |
| Latensi satu permintaan di laptop | Screenshot aplikasi | `72,75 ms` |
| Latensi Warm-Up Lokal | Windows Python 3.11.9 CPU | **`2,034 ms`** |

## 6. Bias, Risiko & Keterbatasan
- **Skor Terlalu Optimistis:** Seluruh metrik di atas *in-domain* dan dipengaruhi near-duplicate. Akurasi pada latar, kamera, dan penandatangan baru belum dievaluasi.
- **Representasi Penandatangan:** Keragaman warna kulit, usia, pakaian, dan sudut kamera terbatas pada sumber dataset publik Kaggle yang dipakai.
- **Confidence Calibration:** Skor probabilitas softmax belum dikalibrasi (*temperature scaling* belum diterapkan); probabilitas tinggi pada input *out-of-distribution* tidak selalu menjamin kebenaran prediksi.

## 7. Menjalankan Inferensi Tanpa Training Ulang
Model sudah ada di Git. Clone repo, pasang `backend/requirements.txt`, lalu jalankan `.\scripts\run_local.ps1`, atau pakai resep Python mandiri di [`../../models/README.md`](../../models/README.md) (diuji 2 Jan 2027: `Prediksi: A (96.39%)`). Cocokkan checksum:

```powershell
(Get-FileHash .\models\signlite_bisindo.onnx -Algorithm SHA256).Hash.ToLower()
```
