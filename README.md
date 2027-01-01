# Day 81 — SignLite BISINDO: Real-Time Indonesian Sign Language Alphabet Studio (ONNX CPU)

> **100 Days of Projects (Day 81/100)** · **Repository:** `https://github.com/MENSTRUE/signlite-bisindo`  
> **Dokumentasi Lengkap:** [Bahasa Indonesia (`docs/id/`)](docs/id/README.md) · [English (`docs/en/`)](docs/en/README.md)

[![ONNX Runtime](https://img.shields.io/badge/ONNX%20Runtime-CPU%20IR8%20Opset17-7c3aed)](#7-model-artifacts-onnx-cpu--checksum)
[![Pytest](https://img.shields.io/badge/Backend%20Pytest-2%2F2%20Passed-10b981)](#9-instalasi-cara-menjalankan--pengujian-windows-powershell)
[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8)](LICENSE)

---

## 1. Identitas Proyek & Executive Summary

**SignLite BISINDO** adalah pengenal **26 huruf abjad Bahasa Isyarat Indonesia (BISINDO, `A–Z`)** dari webcam, gambar, dan video yang berjalan lokal di CPU melalui **ONNX Runtime** (`1.59 ms` median per frame di CPU Kaggle). Proyek ini dilengkapi **FastAPI Backend (REST + WebSocket)**, **Studio 4-Tab React/TypeScript**, *temporal smoothing*, *Text-to-Speech* browser, dan **2 automated tests (`pytest`)**.

* **Masalah Nyata:** BISINDO dan SIBI memakai bentuk isyarat berbeda untuk huruf yang sama. Mencampur keduanya dalam satu label merusak makna data, sedangkan solusi berbasis GPU atau server eksternal menambah biaya dan risiko privasi video.
* **Champion Model:** `mobilenet_v3_small` (pretrained ImageNet, *linear head* 26 kelas), dipilih murni pada split **Validation** (`Macro-F1 = 0.9994`, `Accuracy = 0.9994`, `Balanced Acc = 0.9993`), mengungguli ResNet18 (`0.9962`), Logistic Regression (`0.7491`), CNN dari nol (`0.6704`), dan Majority Baseline (`0.0033`).
* **Held-Out Test (`n = 1.591` gambar):** **Macro-F1 = `0.9987`** (95% Bootstrap CI `0.9966 – 1.0000`), **Accuracy = `0.9987`**, **Top-3 Accuracy = `1.0000`**, hanya 2 salah prediksi.
* **Audit Kebocoran:** `1.514` duplikat persis dibuang via MD5 sebelum *stratified split* 70/15/15 (`train: 7.424` | `val: 1.591` | `test: 1.591`, `cross_split_md5_overlap = 0`). Namun, dataset sumber sudah berisi gambar hasil *flip/rotate* yang tidak dikenali MD5. Pada split simulasi, **62–64% gambar test punya kembaran nyaris identik di train**, sehingga skor test **kemungkinan besar terlalu optimistis** (lihat [Bagian 6](#6-metodologi-eksperimen--evaluasi)).
* **ONNX CPU Parity:** `models/signlite_bisindo.onnx` (`5.9 MB`, `IR=8`, `Opset=17`), `max_abs_diff = 8.34e-06` (`parity_passed: true`).

![SignLite BISINDO Studio — tab Image & Held-Out Samples](assets/screenshots/Screenshot%202027-01-01%20185303.png)
*Tangkapan layar aktual aplikasi lokal yang terhubung ke FastAPI ONNX CPU: status `API ONLINE`, ringkasan metrik, 4 tab, galeri 8 sampel held-out, dan hasil sampel `SIGN-81-002` (`D`, 96.78%, `EXACT MATCH`). Latensi `72.75 ms` pada gambar adalah satu permintaan di laptop, bukan median benchmark.*

---

## 2. Problem Statement, Target Users & Objectives

### Real-World Problem Statement
Latihan mengeja abjad BISINDO membutuhkan umpan balik langsung, tetapi prototipe yang ada bisa terhambat oleh dua hal: data BISINDO dan SIBI yang tercampur, serta ketergantungan pada GPU atau server luar. **SignLite BISINDO** memisahkan kedua sistem isyarat sejak audit data, lalu menjalankan seluruh inferensi di komputer pengguna.

### Target Users & Use Cases
1. **Pembelajar & Edukator BISINDO:** Berlatih 26 huruf lewat webcam, melihat Top-5 confidence, dan mendengar huruf melalui TTS.
2. **Developer Computer Vision:** Memakai REST `/api/predict/*` atau WebSocket `/ws/live` sebagai contoh inferensi ONNX CPU *real-time*.
3. **Researcher / Reviewer:** Mengaudit pemisahan BISINDO/SIBI, deduplikasi, kebocoran *near-duplicate*, dan paritas ONNX.

### Objectives, Scope & Non-Goals
* **In-Scope:** Klasifikasi gambar statis 26 huruf, inferensi webcam/gambar/video, *temporal smoothing* deterministik, TTS lokal, dan dashboard audit.
* **Non-Goals:** Bukan penerjemah kata atau kalimat BISINDO, tidak mengenali SIBI, tidak mendeteksi posisi tangan, dan bukan alat aksesibilitas tersertifikasi.

---

## 3. Before–Now–Next & Status Implementasi

| Fase | Status | Ringkasan |
| :--- | :--- | :--- |
| **Before** | Selesai | Empat dataset Kaggle BISINDO dan SIBI belum diaudit; eksperimen Kaggle membandingkan 5 model/baseline pada `10.606` gambar unik. |
| **Now** | **Terverifikasi** | Pipeline Kaggle selesai (`Test Macro-F1 0.9987`), ONNX tervalidasi (`8.34e-06`), backend lulus `2/2 pytest`, `npm run build` sukses, 8/8 sampel held-out benar di klon bersih, dan kebocoran *near-duplicate* telah diukur. |
| **Next** | Direncanakan | *Group split* dan latih ulang, uji penandatangan serta ruangan baru, detektor tangan, lalu tes otomatis video/WebSocket. |

### Matriks Kematangan Fitur
* ✅ **Berjalan & Teruji:** Inferensi ONNX CPU, `GET /api/health`, `/api/metadata`, `/api/reports`, `/api/predict/sample/{id}`, `POST /api/predict/image` (`pytest`), dan `vite build`.
* 🧪 **Berjalan, Diuji Manual Saja:** `POST /api/predict/frame`, `WS /ws/live` (penguncian huruf, `reset`, penanganan error), dan `POST /api/predict/video` dengan video sintetis.
* ⏳ **Belum Diuji:** Akurasi webcam, klip BISINDO nyata, penandatangan baru, tes UI otomatis, *load testing*, dan instalasi di Windows yang benar-benar baru.
* 📋 **Direncanakan:** *Group split*, detektor tangan, kelas `no-hand`, kalibrasi confidence, autentikasi, Docker, dan CI/CD.

### Roadmap & Kriteria Selesai
| Prioritas | Pekerjaan | Selesai bila |
| :---: | :--- | :--- |
| 1 | *Group split* per foto asal + latih ulang | Daftar file per split diekspor dan tidak ada kembaran lintas split pada ambang 0.98 |
| 2 | Uji eksternal | Macro-F1 pada penandatangan dan ruangan baru dilaporkan terpisah |
| 3 | Tes otomatis | `/api/predict/frame`, `/api/predict/video`, dan `/ws/live` masuk `pytest` |
| 4 | Detektor tangan + kelas `no-hand` | Frame tanpa tangan tidak lagi menghasilkan huruf |

---

## 4. Arsitektur Sistem & Alur Inferensi

```mermaid
flowchart LR
  A[Webcam / Gambar / Video] --> B[React + TS Studio :5173]
  B -->|WebSocket /ws/live atau REST /api/predict| C[FastAPI Backend :8000]
  C --> D[EXIF + RGB + ROI opsional 76% + Resize 224x224 + Normalisasi ImageNet]
  D --> E[ONNX Runtime CPU: signlite_bisindo.onnx -> 26-Class Softmax]
  E --> F[Temporal Smoother: 7 frame, min 4 suara, confidence 0.65, cooldown 1200 ms]
  F --> G[Transkrip Huruf + Text-to-Speech Browser]
```

Gambar tunggal dan fallback HTTP webcam tidak melewati *Temporal Smoother*. Mode video memakai 5 frame, minimal 3 suara, dan cooldown 900 ms.

| Method | Endpoint | Fungsi |
| :--- | :--- | :--- |
| `GET` | `/api/health` · `/api/metadata` · `/api/reports` | Status model, metadata, dan seluruh laporan audit |
| `GET` | `/api/predict/sample/{sample_id}` | Inferensi sampel held-out `SIGN-81-001` s/d `SIGN-81-008` |
| `POST` | `/api/predict/image` | Upload gambar, Top-5 confidence |
| `POST` | `/api/predict/frame` | Frame base64, fallback webcam |
| `POST` | `/api/predict/video` | Video menjadi timeline dan transkrip (maks. 150 frame tersampel) |
| `WS` | `/ws/live` | Streaming webcam dengan *temporal smoothing* |

Detail arsitektur ada di [`docs/id/architecture.md`](docs/id/architecture.md), dan diagram sumber di [`assets/diagrams/inference_pipeline.mmd`](assets/diagrams/inference_pipeline.mmd).

---

## 5. Dataset Sources, Provenance & Audit (Sumber Hulu Asli)

Dataset mentah **tidak disimpan** di repository ini, kecuali 8 sampel uji `320x320` di `models/sample_images/`.

| Folder | Peran | Sumber Hulu Asli | Lisensi | Volume |
| :--- | :--- | :--- | :--- | ---: |
| `dataset_81_1` | **Utama** (Train/Val/Test) | [Kaggle: Indonesian Sign Language (BISINDO) — Agung Ma'ruf](https://www.kaggle.com/datasets/agungmrf/indonesian-sign-language-bisindo) | Belum terverifikasi | 11.470 gambar (`9.956` unik) |
| `dataset_81_2` | **Utama** (Train/Val/Test) | [Kaggle: Abjad Bahasa Isyarat Indonesia (BISINDO) — Meisya Vira](https://www.kaggle.com/datasets/meisyavira/abjad-bahasa-isyarat-indonesia-bisindo) | Belum terverifikasi | 650 gambar (`650` unik) |
| `dataset_81_3` | Audit saja, tidak dilatih | [Kaggle: LEMLITBANG SIBI Alphabets](https://www.kaggle.com/datasets/mlanangafkaar/datasets-lemlitbang-sibi-alphabets) | CC BY 4.0 (menurut notebook) | 1.884 gambar (1.832 berlabel) |
| `dataset_81_4` | Audit saja, tidak dilatih | [Kaggle: Combined SIBI Dataset](https://www.kaggle.com/datasets/alfarizy29/combined-sibi-dataset) | Belum terverifikasi | 2.363 gambar |

* **Yang perlu dilengkapi:** versi Kaggle, tanggal unduh, dan tiga lisensi di atas. Buka setiap halaman saat login, lalu isi [`docs/registri/REGISTRI_DATASET.csv`](docs/registri/REGISTRI_DATASET.csv). Sampai itu selesai, izin redistribusi 8 gambar sampel juga belum terverifikasi.
* **Lokasi arsip lokal:** `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` (`27.922` file, `4.186.295.377` byte).
* **SHA-256 arsip:** `57dc2aba2278f86c82a077f24389ac7c9a524cc021a5df32f58fd4dd09507bab`
* **Cara memperoleh kembali:** cek arsip lokal → backup kedua → Kaggle `loliwibu/day-81-dataset` → empat sumber asli di atas.

### Deduplikasi MD5 & Stratified Split (70/15/15, `SEED = 42`)
`12.120` gambar mentah − `1.514` duplikat persis = **`10.606` gambar unik**, tanpa file rusak. Angka ini sudah dihitung ulang dari arsip asli dan cocok.

* `train`: **7.424** gambar (`26` kelas)
* `val`: **1.591** gambar (`26` kelas)
* `test`: **1.591** gambar (`26` kelas)
* **`cross_split_md5_overlap`: `0`** ([`reports/leakage_audit.json`](reports/leakage_audit.json))

### Audit Near-Duplicate
MD5 hanya mengenali file yang persis sama. Audit gambar menemukan kembaran visual berikut ([`reports/near_duplicate_audit.json`](reports/near_duplicate_audit.json)):

| Temuan pada `10.606` gambar unik | Nilai |
| :--- | ---: |
| File bernama `flip*` / `rotate*` / `augmented_image*` | 3.061 / 3.822 / 1.702 |
| File `flip*` yang merupakan cermin file lain | 99.64% |
| Gambar `dataset_81_2` yang punya kembaran di `dataset_81_1` | 285 dari 650 |
| Gambar test yang punya kembaran di train (5 split simulasi) | **62.3–64.0%** |

![Dataset Overview](assets/plots/01_dataset_overview.png)
*Distribusi 10.606 gambar unik pada 26 huruf (kiri) dan kontribusi kedua dataset BISINDO (kanan).*

---

## 6. Metodologi, Eksperimen & Evaluasi

**Preprocessing:** koreksi EXIF → RGB → resize `224x224` → normalisasi ImageNet. **Augmentasi training:** *random resized crop*, rotasi 12°, dan *color jitter*. *Horizontal flip* tidak ditambahkan, tetapi `dataset_81_1` sendiri sudah berisi gambar tercermin.

**Training:** Kaggle Tesla T4, PyTorch `2.11.0+cu130`, batch 64, AdamW (`weight_decay=1e-4`), *cosine annealing*, *weighted cross-entropy* dengan *label smoothing* 0.05. Learning rate per model ada di [`docs/id/experiments.md`](docs/id/experiments.md).

### Perbandingan 5 Model & Baseline pada Validation Split (`n = 1.591` gambar)
Champion dikunci pada **Validation Macro-F1 tertinggi** (tie-breaker: `accuracy`).

| Model | Trainable | Val Macro-F1 | Val Accuracy | Val Balanced Acc | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`mobilenet_v3_small`** | Ya | **0.9994** | **0.9994** | **0.9993** | **Champion (Locked on Val)** |
| `resnet18_transfer` | Ya | 0.9962 | 0.9962 | 0.9963 | Pembanding Transfer Learning |
| `rgb_patch_logreg` | Ya | 0.7491 | 0.7492 | 0.7487 | Pembanding Klasik |
| `custom_light_cnn` | Ya | 0.6704 | 0.6681 | 0.6672 | CNN dari Nol |
| `baseline_majority` | Tidak | 0.0033 | 0.0446 | 0.0385 | Baseline Mayoritas |

![Learning Curves and Validation Comparison](assets/plots/02_learning_curves.png)
*Kurva Validation Macro-F1 tiga model deep learning (kiri) dan perbandingan 5 model/baseline (kanan).*

### Hasil Final Held-Out Test (`n = 1.591` gambar, dievaluasi satu kali)
* **Macro-F1:** **`0.9987`** (95% Bootstrap CI: `0.9966 – 1.0000`)
* **Accuracy:** **`0.9987`** · **Balanced Accuracy:** **`0.9987`** · **Top-3 Accuracy:** **`1.0000`**
* **Performa Per-Huruf:** 22 huruf mencapai F1 `1.0000`. Empat huruf lainnya ([`reports/test_per_class_metrics.csv`](reports/test_per_class_metrics.csv)):

| Huruf | Precision | Recall | F1 | Support |
| :---: | :---: | :---: | :---: | ---: |
| `J` | 1.0000 | 0.9841 | 0.9920 | 63 |
| `R` | 0.9833 | 1.0000 | 0.9916 | 59 |
| `U` | 1.0000 | 0.9828 | 0.9913 | 58 |
| `V` | 0.9846 | 1.0000 | 0.9922 | 64 |

* **Dua kesalahan:** `U` ditebak `V` (confidence `0.5295`) dan `J` ditebak `R` (`0.2493`). Keduanya file `rotate*` dan berada di bawah ambang `0.65`, sehingga tidak ikut memberi suara di mode webcam.
* **Catatan Kejujuran Ilmiah (Mengapa Macro-F1 `0.9987`?):** Mencocokkan thumbnail `32x32` ke gambar train terdekat, tanpa model sama sekali, sudah menghasilkan akurasi `91.1–92.5%` pada split simulasi. Artinya split ini terlalu mudah, dan `0.9987` adalah skor *in-domain*, bukan akurasi dunia nyata. Notebook tidak menyimpan daftar file per split, jadi angka kembaran berasal dari simulasi prosedur yang sama. Skor dengan *group split* dan akurasi webcam **belum dievaluasi**.

![Held-Out Test Confusion Matrix and Per-Letter F1](assets/plots/03_test_evaluation.png)
*Confusion matrix 26 kelas pada held-out test (kiri) dan F1 per huruf pada `mobilenet_v3_small` (kanan).*

---

## 7. Model Artifacts, ONNX CPU & Checksum

Seluruh artefak Kaggle tercatat di [`reports/artifact_manifest.json`](reports/artifact_manifest.json) (**`33/33` cocok SHA-256** di disk lokal dan di dalam ZIP Kaggle).

| File | Lokasi | Ukuran (byte) | SHA-256 |
| :--- | :--- | ---: | :--- |
| `signlite_bisindo.onnx` | **Git** | 6.187.648 | `87b7cf99a2821bc125af32f6ecc565f04b09ffbb826c37256c0f4df5c973409d` |
| `mobilenet_v3_small.pt` | Lokal + ZIP | 6.301.973 | `0923f4973ef826bbee113b74c633fc8ebf27f0c4fe4fdb83767f2190afe2cda3` |
| `resnet18_transfer.pt` | Lokal + ZIP | 44.835.659 | `9d50a4d854243800129de750b5f458f7ed61217534d68df2ab43efacecd97f25` |
| `custom_light_cnn.pt` | Lokal + ZIP | 1.594.741 | `23c0ec33b40565e30b1fd4f4326c4ea05e05174df9aac19e44b1feb47df1c696` |

* **Kontrak ONNX:** input `image` `float32[batch, 3, 224, 224]`, output `logits` `float32[batch, 26]` berurutan `A–Z`.
* **Metadata & Kebijakan:** `models/model_metadata.json`, `models/gesture_policy.json`, `models/sample_signs.json` (8 sampel held-out).
* **Validasi Paritas (`reports/onnx_validation.json`):** `max_abs_diff = 8.3447e-06` pada 32 gambar, median `1.59 ms`, p95 `1.769 ms` (inferensi saja, CPU Kaggle).
* **Mengunduh model:** ONNX ikut saat `git clone`. Checkpoint `.pt` belum punya tautan publik; ambil dari `day81_signlite_bisindo_artifacts.zip` lokal.

---

## 8. Struktur Repository Aktual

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
│   └── sample_images/ (8 sampel held-out .jpg)
├── reports/
│   ├── README.md
│   ├── artifact_manifest.json
│   ├── auxiliary_sources_audit.json
│   ├── dataset_audit.json
│   ├── experiment_config.json
│   ├── history_custom_light_cnn.csv
│   ├── history_mobilenet_v3_small.csv
│   ├── history_resnet18_transfer.csv
│   ├── leakage_audit.json
│   ├── near_duplicate_audit.json
│   ├── onnx_validation.json
│   ├── split_summary.csv
│   ├── test_errors_top.csv
│   ├── test_metrics.json
│   ├── test_per_class_metrics.csv
│   ├── validation_comparison.csv
│   └── validation_selection.json
├── assets/
│   ├── README.md
│   ├── plots/ (01_dataset_overview.png, 02_learning_curves.png, 03_test_evaluation.png)
│   ├── diagrams/ (inference_pipeline.mmd)
│   ├── screenshots/ (Screenshot 2027-01-01 185303.png)
│   └── examples/ (.gitkeep)
├── backend/
│   ├── README.md
│   ├── AGENTS.md
│   ├── requirements.txt
│   ├── app/ (main.py, api/routes/, core/, inference/, schemas/, services/)
│   └── tests/test_api.py
├── frontend/
│   ├── README.md
│   ├── AGENTS.md
│   ├── package.json
│   └── src/ (components/, pages/, hooks/, services/, types/, styles/)
├── scripts/
│   ├── README.md
│   ├── run_local.ps1
│   └── audit_near_duplicates.py
└── docs/
    ├── README.md
    ├── id/ (12 dokumen Bahasa Indonesia)
    ├── en/ (12 dokumen English)
    └── registri/ (REGISTRI_DATASET.csv, REGISTRI_MODEL.csv)
```

File `models/*.pt` tidak ikut ke Git (`.gitignore`).

---

## 9. Instalasi, Cara Menjalankan & Pengujian (Windows PowerShell)

### Prasyarat
* Python **3.11** (teruji di Python 3.11.9) + `pip`
* Node.js **18+** & `npm`
* Tidak memerlukan GPU untuk inferensi.

### Setup & Jalankan Tanpa Training Ulang
```powershell
git clone -c core.autocrlf=false https://github.com/MENSTRUE/signlite-bisindo.git
cd signlite-bisindo

# 1. Backend Setup & Pytest (2/2 tests), dari root repository
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python -m pytest -v

# 2. Jalankan Backend API (Terminal 1)
Copy-Item .env.example .env
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --env-file .env
```

```powershell
# 3. Frontend Setup & Dev Server (Terminal 2)
cd frontend
npm install
npm run build
npm run dev
```

Buka `http://localhost:5173`. Setelah setup pertama, kedua server bisa dibuka sekaligus dengan `.\scripts\run_local.ps1`, tetapi skrip itu tidak membaca `.env`.

### Cek Model & Inferensi Cepat
```powershell
(Get-FileHash .\models\signlite_bisindo.onnx -Algorithm SHA256).Hash.ToLower()
Invoke-RestMethod http://127.0.0.1:8000/api/health
Invoke-RestMethod http://127.0.0.1:8000/api/predict/sample/SIGN-81-002
```

### Backup & Pemulihan
| Skenario | Langkah |
| :--- | :--- |
| Laptop hilang/ganti | `git clone`, lalu ulangi setup di atas; model ONNX sudah ikut |
| Model ONNX rusak | `git checkout -- models/signlite_bisindo.onnx`, lalu cocokkan SHA-256 |
| Checkpoint `.pt` hilang | Ekstrak dari `day81_signlite_bisindo_artifacts.zip` |
| Perlu training ulang | Siapkan dataset (Bagian 5), jalankan notebook di Kaggle GPU T4 dengan Internet ON |

Dataset dan checkpoint `.pt` baru terbukti tersimpan di drive `D:`, sehingga **backup kedua masih diperlukan**. Perintah backup dan pemulihan lengkap ada di [`docs/id/reproducibility.md`](docs/id/reproducibility.md); solusi error umum ada di [`docs/id/troubleshooting.md`](docs/id/troubleshooting.md).

---

## 10. Claim Boundaries, Known Limitations & Security

* **Bukan Akurasi Dunia Nyata:** `0.9987` berlaku untuk split notebook yang berisi *near-duplicate*. Kinerja di webcam, ruangan, dan penandatangan baru belum diukur; penggunaan webcam teramati kurang stabil.
* **Huruf Statis Saja:** Model selalu menebak salah satu dari 26 huruf, termasuk saat tidak ada tangan, dan confidence belum dikalibrasi.
* **Huruf Berulang:** Isyarat yang ditahan dapat tercatat lagi setelah *cooldown*. Video uji A-D-G menghasilkan `AADDDGGG`.
* **Reproducibility Training:** Notebook dan seed tersedia, tetapi training ulang belum pernah diuji dan daftar file per split tidak tersimpan.
* **Privasi:** Inferensi berjalan di backend lokal dan media tidak disimpan permanen; file sementara video dihapus setelah analisis.
* **Keamanan:** Prototipe untuk demo lokal. Belum ada autentikasi atau batas ukuran unggahan, dan CORS menjadi `*` bila backend dijalankan tanpa `--env-file .env`.

Hasil audit klaim dan status PASS/FAIL/UNKNOWN ada di [`docs/id/audit_dokumentasi.md`](docs/id/audit_dokumentasi.md).

---

## 11. Navigasi Dokumentasi Lengkap & Lisensi

* **Panduan Agent:** [`AGENTS.md`](AGENTS.md) · [`backend/AGENTS.md`](backend/AGENTS.md) · [`frontend/AGENTS.md`](frontend/AGENTS.md)
* **Dokumentasi Komponen:** [`backend/README.md`](backend/README.md) · [`frontend/README.md`](frontend/README.md) · [`models/README.md`](models/README.md) · [`notebooks/README.md`](notebooks/README.md) · [`reports/README.md`](reports/README.md) · [`assets/README.md`](assets/README.md) · [`scripts/README.md`](scripts/README.md)
* **Dokumentasi Teknis Mendalam:** [`docs/id/README.md`](docs/id/README.md) (Bahasa Indonesia) · [`docs/en/README.md`](docs/en/README.md) (English)
* **Model & Dataset:** [Model Card](docs/id/model_card.md) · [Dataset Card](docs/id/dataset_provenance.md) · [Registri Model](docs/registri/REGISTRI_MODEL.csv) · [Registri Dataset](docs/registri/REGISTRI_DATASET.csv)
* **Referensi Model:** Howard et al. (2019), *Searching for MobileNetV3*; He et al. (2016), *Deep Residual Learning for Image Recognition*.
* **Lisensi:** Kode proyek dirilis di bawah **[MIT License](LICENSE)**. Lisensi dataset mengikuti sumber masing-masing (Bagian 5) dan tidak tercakup oleh MIT.
