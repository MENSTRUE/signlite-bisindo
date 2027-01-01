# SignLite BISINDO — Real-Time Indonesian Sign Language Alphabet Studio (Day 81 / 100)

> **100 Days of Projects — Day 81/100** | **Domain:** Computer Vision & Accessibility  
> **Status:** Research Prototype (Pipeline ONNX CPU Terverifikasi + Aplikasi Web Lokal Berjalan)  
> **Bahasa Dokumentasi:** Bahasa Indonesia (Utama) · [Dokumentasi Detail ID](docs/id/README.md) · [Detailed Docs EN](docs/en/README.md) · [Indeks Docs](docs/README.md)  
> **Repository Proyek:** `https://github.com/MENSTRUE/signlite-bisindo.git`  
> **Standar Dokumentasi:** `https://github.com/MENSTRUE/documentation` (`prompts/MASTER_PROMPT_DOKUMENTASI.md`)

---

## 1. Identitas Proyek
- **Nama Proyek:** SignLite BISINDO (`signlite-bisindo`)
- **Batch / Hari:** Day 81 dari 100 Days of Projects
- **Tugas Machine Learning:** Klasifikasi Citra 26-Kelas Abjad BISINDO (`A–Z`, *single-label classification*)
- **Model Champion:** `mobilenet_v3_small` (PyTorch transfer learning -> ONNX Runtime CPU Opset 17, `5.9 MB`)
- **Stack Aplikasi:** FastAPI + WebSockets + ONNX Runtime CPU (`backend/app/`) · React 18 + TypeScript + Vite (`frontend/`)
- **Lisensi Kode:** MIT License ([`LICENSE`](LICENSE))

## 2. Gambaran Umum Profesional
**SignLite BISINDO** adalah sistem *computer vision* end-to-end dan studio web lokal untuk mengenali **26 huruf abjad Bahasa Isyarat Indonesia (BISINDO, `A–Z`)** secara *real-time* di CPU standar tanpa memerlukan GPU lokal. Proyek ini menggabungkan pipeline eksperimen Kaggle GPU yang dapat direproduksi (`notebooks/day81_signlite_bisindo.ipynb`), audit pemisahan semantik BISINDO vs SIBI, deduplikasi MD5 *zero-leakage*, ekspor ONNX Runtime CPU terverifikasi paritas numerik, layanan backend modular FastAPI (REST + WebSocket), serta antarmuka React/TypeScript dengan *temporal majority smoothing* dan *Text-to-Speech* (TTS) lokal di browser.

## 3. Ringkasan Eksekutif
- **Kemurnian Semantik Data:** Hanya dua dataset BISINDO (2-tangan) yang dipakai untuk training (`12,120` foto mentah -> `10,606` foto unik setelah membuang `1,514` duplikat MD5 eksak). Dua dataset SIBI (1-tangan, `4,195` foto berlabel A–Z) diaudit terpisah dan **tidak dicampur** ke training agar gestur tidak saling bertabrakan.
- **Performa Held-Out Test (`n = 1,591`, dievaluasi 1 kali):** `mobilenet_v3_small` mencapai **99,87% Macro-F1** (95% Bootstrap CI: `99,66% – 100,00%`), **99,87% Accuracy**, **99,87% Balanced Accuracy**, dan **100,00% Top-3 Accuracy** (hanya 2 salah klasifikasi dari 1.591 gambar).
- **Performa Runtime CPU (`models/signlite_bisindo.onnx`):** Ukuran `5,9 MB`, paritas numerik terhadap PyTorch `max_abs_diff = 8,34e-06` (`parity_passed: true`), latensi median **`1,59 ms`** di CPU Kaggle (~`629,1 FPS`) dan **`2,034 ms`** saat *warm-up* pada pengujian lokal Windows.
- **Catatan Keterbatasan Jujur:** Dataset publik BISINDO didominasi foto *close-up* tangan berlatar seragam. Pada *live webcam* ruangan baru (*domain shift*), kestabilan prediksi lebih rendah dibandingkan angka uji *held-out*—ditangani sebagian oleh panduan ROI dan *temporal smoothing*, namun memerlukan tahap detektor tangan khusus untuk reliabilitas produksi.

## 4. Pernyataan Masalah Dunia Nyata
Komunitas Tuli di Indonesia mayoritas berkomunikasi menggunakan **BISINDO** (*Bahasa Isyarat Indonesia*), bahasa isyarat alami berbasis dua tangan yang berbeda struktur visualnya dari **SIBI** (*Sistem Isyarat Bahasa Indonesia*, satu tangan). Dua hambatan teknis umum pada prototipe pengenalan isyarat publik adalah:
1. **Kontaminasi Label:** Mencampur dataset BISINDO dan SIBI dalam satu kelas huruf sehingga model kebingungan membedakan gestur 1-tangan vs 2-tangan.
2. **Ketergantungan GPU & Cloud:** Model berat yang membutuhkan server GPU atau mengirim video wajah/tangan pengguna ke API eksternal, menimbulkan kendala privasi dan biaya akses.

## 5. Pengguna Target dan Kasus Penggunaan
- **Pembelajar Bahasa Isyarat & Edukator:** Berlatih mengeja abjad BISINDO (`A–Z`) dengan umpan balik probabilitas Top-5 dan suara TTS lokal.
- **Peneliti & Engineer Computer Vision:** Mempelajari alur audit kebocoran MD5, pemisahan semantik BISINDO/SIBI, ekspor ONNX CPU Opset 17, dan integrasi WebSocket FastAPI–React.
- **Evaluator Portofolio:** Memverifikasi sampel uji *held-out* secara langsung (`1-Click Verification`) beserta laporan audit asli di dashboard aplikasi.

## 6. Tujuan dan Pertanyaan Penelitian
1. Apakah deduplikasi MD5 ketat dan pemisahan dataset SIBI dari BISINDO menghasilkan pipeline klasifikasi 26 huruf yang dapat diaudit tanpa kebocoran duplikat eksak?
2. Seberapa besar keunggulan *transfer learning* ringan (`mobilenet_v3_small`, `resnet18_transfer`) dibandingkan *classical CV* (`rgb_patch_logreg`) dan CNN dari nol (`custom_light_cnn`) pada data BISINDO?
3. Apakah ekspor ONNX Opset 17 di CPU mampu mempertahankan paritas numerik `< 1e-4` sekaligus latensi inferensi `< 5 ms/frame`?

## 7. Ruang Lingkup dan Non-Goals
- **Masuk Ruang Lingkup (In-Scope):** Klasifikasi statis 26 abjad BISINDO (`A–Z`), ekspor ONNX CPU, inferensi lokal (Live Webcam, Image Upload, Held-Out Samples, Video Upload), *temporal smoothing* deterministik, TTS browser lokal, dan audit dokumentasi lengkap.
- **Di Luar Ruang Lingkup (Non-Goals):** Penerjemahan kalimat BISINDO dinamis/berkelanjutan, dukungan abjad SIBI 1-tangan, deteksi *keypoint* kerangka tangan (MediaPipe), serta sertifikasi perangkat medis/aksesibilitas klinis.

## 8. Before–Now–Next
- **Before (Kondisi Awal):** Empat arsip mentah Kaggle (BISINDO + SIBI) memiliki `1,514` duplikat eksak pada folder utama, tanpa audit semantik, tanpa benchmark pembanding, dan tanpa aplikasi inferensi CPU lokal.
- **Now (Kondisi Terverifikasi Saat Ini):** Pipeline Kaggle selesai (`mobilenet_v3_small` **99,87% Held-Out Macro-F1**, ONNX CPU `5,9 MB` paritas `8,34e-06`), struktur repository selaras **FIXED STANDARD** (`backend/app/`, `frontend/src/`, `docs/id/`, `docs/en/`), `pytest -v` lulus (`2 passed`), `npm run build` lulus (`0 error`), dan UI lokal terverifikasi aktif di `http://localhost:5173/`.
- **Next (Prioritas Berikutnya):** Menambahkan tahap detektor/crop tangan otomatis (MediaPipe Hands / YOLO-Hand) sebelum klasifikasi untuk menekan *domain shift* webcam, menambahkan uji otomatis `pytest` untuk `/api/predict/video` dan `/ws/live`, serta mengumpulkan klip uji multi-ruangan dengan *signer-ID group split*.

## 9. Status Implementasi Saat Ini
| Komponen / Fitur | Status | Bukti Verifikasi |
| :--- | :--- | :--- |
| Pipeline Training, Audit & ONNX Export (`notebooks/day81_signlite_bisindo.ipynb`) | **Selesai & Terverifikasi** | Log eksekusi Kaggle GPU T4 + 34 file dalam `day81_signlite_bisindo_artifacts.zip` (`52,46 MB`) |
| Backend REST API (`/api/health`, `/api/metadata`, `/api/reports`, `/api/predict/image`, `/api/predict/sample/{id}`) | **Berjalan & Teruji Otomatis** | `pytest -v` (`2 passed`) + verifikasi browser lokal (`API ONLINE · 2.034 ms`, sampel `D` & `G` `EXACT MATCH`) |
| Frontend 4-Tab Studio (`frontend/src/pages/`) | **Berjalan & Teruji Build** | `npm run build` (`tsc -b && vite build` 0 error) + tangkapan layar aplikasi berjalan |
| Live Webcam WebSocket (`WS /ws/live`) + Fallback `/api/predict/frame` | **Diimplementasikan (Kendala Domain Shift)** | Jalan di browser; akurasi di ruangan baru belum setabil sampel *close-up* |
| Video Batch Decoder (`POST /api/predict/video`) | **Diimplementasikan — Belum Diuji E2E** | Kode tervalidasi sintaks/skema; belum ada pengujian *pytest* atau uji klip `.mp4` BISINDO nyata |
| Local Web Speech TTS (`useSpeech.ts`) | **Diimplementasikan — Bergantung Browser/OS** | Menggunakan `window.speechSynthesis` lokal (`id-ID` / `en-US`) |
| Deployment Cloud / HTTPS / Docker | **Direncanakan (Belum Diimplementasikan)** | Baru tersedia panduan konfigurasi di [`docs/id/deployment.md`](docs/id/deployment.md) |

## 10. Fitur Utama dan Kematangan Fitur
1. **ONNX Runtime CPU Engine (`backend/app/inference/onnx_engine.py`):** *Warm-up* otomatis saat *startup*, *preprocessing chirality-safe* (tanpa *horizontal flip*), output Top-5 probabilitas, *Top-1/Top-2 margin*, dan *normalized Shannon entropy*. *(Matang — Terverifikasi)*
2. **Held-Out Sample 1-Click Inspector (`ImageInspectorPage.tsx`):** Memverifikasi 8 sampel asli dari *held-out test set* dengan badge `EXACT MATCH / MISMATCH` serta unggah foto *drag-and-drop*. *(Matang — Terverifikasi)*
3. **Model & Data Audit Dashboard (`AuditDashboardPage.tsx`):** Menampilkan data langsung dari `reports/` (deduplikasi MD5, tabel 5 model, F1 per huruf A–Z, tautan sumber Kaggle, dan 3 plot evaluasi). *(Matang — Terverifikasi)*
4. **Live Webcam Stream & 26-Class Activation Matrix (`WebcamStudioPage.tsx`):** Stream WebSocket dengan panduan ROI 76%, kontrol *Confidence Floor* & *Cooldown*, *Temporal Stability Lock*, dan ekspor transkrip `.txt`. *(Prototipe — Terpengaruh Domain Shift)*
5. **Video Batch Decoder (`VideoAnalyzerPage.tsx`):** Ekstraksi *keyframe* via OpenCV + *temporal smoothing* menjadi transkrip huruf. *(Prototipe — Belum Diuji Klip Nyata)*

## 11. Arsitektur Sistem
```mermaid
flowchart LR
  A[Live Webcam / Video / Image Upload] --> B[React + TypeScript Studio :5173]
  B -->|WS /ws/live atau REST /api/predict/*| C[FastAPI Modular Backend :8000]
  C --> D[Chirality-Safe Preprocessor: EXIF -> RGB -> Optional ROI 76% -> 224x224 ImageNet Norm]
  D --> E[ONNX Runtime CPU: models/signlite_bisindo.onnx -> 26-Class Softmax + Margin + Entropy]
  E --> F[Deterministic TemporalSmoother: 7-Frame Window, >=4 Votes, Conf >=0.65, 1200ms Cooldown]
  F --> G[Spelled Transcript + Local Browser Web Speech TTS]
```
Diagram sumber: [`assets/diagrams/inference_pipeline.mmd`](assets/diagrams/inference_pipeline.mmd). Detail teknis: [`docs/id/architecture.md`](docs/id/architecture.md).

## 12. Alur Kerja End-to-End
1. **Akuisisi & Audit Data (Kaggle):** Pemindaian 4 folder sumber -> pemisahan BISINDO vs SIBI -> verifikasi integritas PIL + hash MD5 -> penghapusan 1.514 duplikat -> *stratified split* 70/15/15.
2. **Eksperimen & Seleksi Model:** Pelatihan 5 model pembanding -> kunci champion pada *Validation Macro-F1* (`mobilenet_v3_small`).
3. **Evaluasi & Ekspor:** Uji 1 kali pada *Held-Out Test* (`n = 1,591`) -> ekspor ONNX Opset 17 -> uji paritas PyTorch vs ONNX (`max_abs_diff = 8,34e-06`) -> pengemasan ZIP + manifest SHA-256.
4. **Layanan Lokal:** Ekstraksi artefak ke `models/`, `reports/`, `assets/` -> jalankan FastAPI (`backend.app.main:app`) + Vite Studio (`frontend/`) -> inferensi real-time sepenuhnya di CPU lokal tanpa training ulang.

## 13. Sumber Dataset dan Provenance
Keempat sumber dikurasi ke input Kaggle `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo` dan dicatat di `reports/auxiliary_sources_audit.json` (detail lengkap di [`docs/id/dataset_provenance.md`](docs/id/dataset_provenance.md)):

| Folder | Peran | Nama & Tautan Hulu Asli | Sistem Isyarat | Gambar Mentah | Berlabel A–Z |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `dataset_81_1` | **Primary Train/Val/Test** | [Indonesian Sign Language (BISINDO) — Agung Ma'ruf](https://www.kaggle.com/datasets/agungmrf/indonesian-sign-language-bisindo) | BISINDO (2-tangan) | 11,470 | 11,470 (26 kelas) |
| `dataset_81_2` | **Primary Train/Val/Test** | [Abjad Bahasa Isyarat Indonesia (BISINDO) — Meisya Vira](https://www.kaggle.com/datasets/meisyavira/abjad-bahasa-isyarat-indonesia-bisindo) | BISINDO (2-tangan) | 650 | 650 (26 kelas) |
| `dataset_81_3` | **Secondary Audited Only** | [LEMLITBANG SIBI Alphabets](https://www.kaggle.com/datasets/mlanangafkaar/datasets-lemlitbang-sibi-alphabets) | SIBI (1-tangan, dikecualikan) | 1,884 | 1,832 (26 kelas) |
| `dataset_81_4` | **Secondary Audited Only** | [Combined SIBI Dataset](https://www.kaggle.com/datasets/alfarizy29/combined-sibi-dataset) | SIBI (1-tangan, dikecualikan) | 2,363 | 2,363 (26 kelas) |

**Penyimpanan Lokal & Cara Memperoleh Kembali:** Arsip mentah lokal disimpan di luar repository Git pada `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` (`27,922` file). Untuk memperoleh ulang dari nol, unduh keempat tautan Kaggle di atas (atau tambahkan input Kaggle `loliwibu/day-81-dataset` jika publik/milik pribadi).

## 14. Lisensi Dataset dan Atribusi
- `dataset_81_3` (LEMLITBANG SIBI Alphabets): **CC BY 4.0** (tercatat di notebook & metadata).
- `dataset_81_1`, `dataset_81_2`, `dataset_81_4`: **[Belum Terverifikasi secara eksplisit pada log audit]** — nomor versi dataset, tanggal unduh pasti, dan tag lisensi Kaggle masing-masing wajib diverifikasi ulang langsung di halaman Kaggle sumber sebelum redistribusi komersial.
- Tidak ada gambar dataset mentah yang dikomit ke repository Git ini (kecuali 8 sampel uji *held-out* berukuran `320x320` di `models/sample_images/` untuk demo verifikasi).

## 15. Discovery dan Audit Dataset
- Total gambar primer BISINDO terbaca: **`12,120`** (`26` kelas, `0` file rusak/korup).
- Total gambar sekunder SIBI diaudit: **`4,195`** berlabel A–Z (dikeluarkan total dari training BISINDO).
- Duplikat MD5 eksak yang dihapus pada primer BISINDO: **`1,514`** (`12,49%` dari data mentah).
- Total gambar primer BISINDO unik akhir: **`10,606`** (`reports/leakage_audit.json`, `reports/dataset_audit.json`).

## 16. Definisi Label dan Kelas
- **26 Kelas Abjad BISINDO:** `["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]` dengan indeks `0`–`25`.
- Urutan kelas dikunci identik di `models/model_metadata.json`, `models/gesture_policy.json`, dan `backend/app/services/prediction_service.py`.

## 17. Pembersihan Data dan Preprocessing
- **Verifikasi Integritas:** Setiap gambar dibuka dengan `PIL.Image.verify()` dan dihitung MD5-nya (`0` korup).
- **Normalisasi Orientasi & Warna:** `ImageOps.exif_transpose(im).convert("RGB")`.
- **Transformasi Evaluasi & Inferensi:** Resize bilinear ke `224x224` -> skala `[0, 1]` -> normalisasi ImageNet (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`) -> tensor `NCHW float32`.
- **Augmentasi Training (Chirality-Safe):** `RandomResizedCrop(224, scale=(0.78, 1.0), ratio=(0.85, 1.15))`, `RandomRotation(12°)`, `ColorJitter(0.25, 0.25, 0.20, 0.04)`. **`RandomHorizontalFlip` dinonaktifkan** demi mempertahankan kiralitas isyarat dua tangan BISINDO.

## 18. Pembagian Dataset dan Distribusi Sampel
Split terstratifikasi **70% / 15% / 15%** (`SEED = 42`) dilakukan **setelah** deduplikasi MD5 (`reports/split_summary.csv`):

| Split | Jumlah Gambar | Persentase | Overlap MD5 Lintas Split |
| :--- | :---: | :---: | :---: |
| Train | 7,424 | 70,00% | 0 |
| Validation | 1,591 | 15,00% | 0 |
| Held-Out Test | 1,591 | 15,00% | 0 |
| **Total Unik** | **10,606** | **100,00%** | **0 (`verified_disjoint: true`)** |

*Catatan:* Distribusi jumlah gambar eksak per huruf (A–Z) tersimpan di file lokal `reports/split_summary.csv` dan `reports/dataset_audit.json`.

## 19. Penilaian Duplikat dan Kebocoran Data
- **Terverifikasi Bersih (Exact Duplicate):** `1,514` duplikat byte-level dihapus sebelum split; `cross_split_md5_overlap = 0`.
- **Risiko Kebocoran Terbuka (Near-Duplicate / Session Leakage):** Dataset sumber tidak menyertakan metadata `signer_id` atau `session_id` dan mengandung frame video berurutan dengan pencahayaan/latar sangat mirip. Akibatnya, frame hampir identik secara visual berpotensi tersebar di train/val/test (terindikasi dari baseline klasik `rgb_patch_logreg` yang sudah meraih 74,91% Macro-F1). Risiko ini didokumentasikan secara transparan di [`docs/id/limitations.md`](docs/id/limitations.md).

## 20. Arsitektur Model
- **Champion:** `torchvision.models.mobilenet_v3_small` (bobot pretrained ImageNet, layer linear akhir diganti menjadi 26 kelas).
- **Pembanding:** `resnet18_transfer` (pretrained ImageNet + Dropout `0.25`), `custom_light_cnn` (4 blok Conv2d-BatchNorm-SiLU `32->64->128->256` + AdaptiveAvgPool + Dropout `0.30`), `rgb_patch_logreg` (downsampled 16x16 RGB + histogram warna 3x16 bin + StandardScaler + LogisticRegression `C=0.5`), dan `baseline_majority`.

## 21. Desain Eksperimen dan Baseline
Semua 5 model dievaluasi pada split validasi yang persis sama (`n = 1,591`). `baseline_majority` dan `rgb_patch_logreg` berfungsi sebagai batas bawah (*sanity check*) dan indikator tingkat kemiripan latar/warna dataset. Detail lengkap di [`docs/id/experiments.md`](docs/id/experiments.md).

## 22. Konfigurasi Pelatihan
- **Platform:** Kaggle Notebook, GPU Tesla T4 (`PyTorch 2.11.0+cu130`, `ONNX Runtime 1.32.0`).
- **Seed & Determinisme:** `SEED = 42`, `torch.backends.cudnn.deterministic = True`, `benchmark = False`.
- **Batch Size:** `64` · **Loss:** Class-weighted `CrossEntropyLoss` (`label_smoothing = 0.05`) · **Optimizer:** `AdamW(weight_decay = 1e-4)` · **Scheduler:** `CosineAnnealingLR` · **AMP:** Aktif (`GradScaler`).
- **Epoch & LR:** `mobilenet_v3_small` (12 epoch, `lr=8e-4`), `resnet18_transfer` (10 epoch, `lr=4e-4`), `custom_light_cnn` (12 epoch, `lr=1.5e-3`).

## 23. Logika Seleksi Champion
Champion dikunci semata-mata pada **Validation Macro-F1** (dengan *tie-breaker* Validation Accuracy) di antara model *deep learning* (`reports/validation_selection.json`). `mobilenet_v3_small` unggul tertinggi pada Validation Macro-F1 (`0.999363` vs `resnet18_transfer` `0.996247`) sekaligus jauh lebih ringan (`5,9 MB`) untuk inferensi CPU *real-time*.

## 24. Metrik Validasi (`n = 1,591`)
Sumber: `reports/validation_comparison.csv`

| Peringkat | Model | Val Macro-F1 | Val Accuracy | Val Balanced Acc |
| :---: | :--- | :---: | :---: | :---: |
| 1 | **`mobilenet_v3_small` (Champion)** | **99,94%** (`0.999363`) | **99,94%** (`0.999371`) | **99,93%** (`0.999337`) |
| 2 | `resnet18_transfer` | 99,62% (`0.996247`) | 99,62% (`0.996229`) | 99,63% (`0.996276`) |
| 3 | `rgb_patch_logreg` | 74,91% (`0.749075`) | 74,92% (`0.749214`) | 74,87% (`0.748707`) |
| 4 | `custom_light_cnn` | 67,04% (`0.670375`) | 66,81% (`0.668133`) | 66,72% (`0.667246`) |
| 5 | `baseline_majority` | 0,33% (`0.003286`) | 4,46% (`0.044626`) | 3,85% (`0.038462`) |

## 25. Metrik Final Held-Out Test (`n = 1,591`, Dievaluasi 1 Kali)
Sumber: `reports/test_metrics.json` & `reports/onnx_validation.json`

| Metrik | Nilai Terverifikasi |
| :--- | :---: |
| **Test Macro-F1** | **99,87%** (`0.998737`) |
| **Test Macro-F1 95% Bootstrap CI** (300 resample) | **`99,66% – 100,00%`** (`0.996646 – 1.000000`) |
| **Test Accuracy** | **99,87%** (`0.998743` · 1.589 benar / 2 salah) |
| **Test Balanced Accuracy** | **99,87%** (`0.998726`) |
| **Test Top-3 Accuracy** | **100,00%** (`1.000000`) |
| **ONNX CPU Parity (`max_abs_diff`)** | **`8,34e-06`** (`parity_passed: true`) |
| **ONNX CPU Latency (Kaggle / 50 runs)** | Median **`1,59 ms`** · p95 **`1,769 ms`** · **`~629,1 FPS`** |

## 26. Metrik Per-Kelas, Confusion Matrix & Visualisasi Aset Nyata
Seluruh grafik berikut dihasilkan langsung oleh eksekusi nyata `notebooks/day81_signlite_bisindo.ipynb`:

![Dataset Overview — Distribusi 26 Huruf BISINDO dan Kontribusi Sumber](assets/plots/01_dataset_overview.png)
*Interpretasi:* Menampilkan sebaran 10.606 gambar unik lintas 26 kelas A–Z (kiri) dan dominasi kontribusi sumber primer `dataset_81_1` dibanding `dataset_81_2` (kanan).

![Learning Curves dan Perbandingan 5 Model pada Validation Set](assets/plots/02_learning_curves.png)
*Interpretasi:* `mobilenet_v3_small` dan `resnet18_transfer` konvergen cepat di atas 95% sejak epoch 1 dan melampaui 99,6% pada akhir training, jauh mengungguli `custom_light_cnn` (67,04%) dan `rgb_patch_logreg` (74,91%).

![Confusion Matrix dan F1 Per-Huruf pada Held-Out Test Set](assets/plots/03_test_evaluation.png)
*Interpretasi:* Diagonal matriks kebingungan pada 1.591 gambar *held-out* nyaris sempurna (hanya 2 kesalahan total), dengan skor F1 per huruf merata mendekati 1,00. Nilai numerik eksak per kelas dan daftar 2 file kesalahan tersimpan di `reports/test_per_class_metrics.csv` dan `reports/test_errors_top.csv`.

*Status Aset Visual Tambahan:* `assets/screenshots/` dan `assets/examples/` saat ini masih berisi `.gitkeep` (belum ada file gambar dikomit; tangkapan layar aplikasi lokal yang sudah berjalan dapat disimpan manual ke `assets/screenshots/`).

## 27. Analisis Kesalahan dan Interpretasi Hasil
- Dari 1.591 sampel uji *held-out*, model hanya melakukan **2 kesalahan klasifikasi** dan mencapai **100,00% Top-3 Accuracy**, artinya label benar selalu berada dalam 3 tebakan teratas.
- Rincian nama file dan pasangan `(true_label, pred_label)` untuk 2 kesalahan tersebut tidak tercetak di log konsol Kaggle dan harus dibaca langsung dari `reports/test_errors_top.csv` di repository lokal.
- Perbedaan tajam antara performa *held-out* (99,87%) dan *live webcam* lintas ruangan disebabkan oleh **domain shift** (foto latih berupa *close-up* tangan berlatar polos, sedangkan webcam menangkap ruangan penuh).

## 28. Artefak Model dan Kontrak Inferensi
- **Artefak Aktif:** `models/signlite_bisindo.onnx` (`5,9 MB`, Opset 17, IR v8) — sudah terkomit langsung ke GitHub (`< 10 MB`, tidak perlu Git LFS).
- **Checksum Integritas:** SHA-256 seluruh artefak tersimpan di `reports/artifact_manifest.json` (nilai string hash tiap file dapat diverifikasi langsung via PowerShell — lihat bagian Reproducibility).
- **Kontrak Input/Output ONNX:** Input `image` shape `[batch, 3, 224, 224]` (`float32`, RGB ImageNet-normalized) -> Output `logits` shape `[batch, 26]` (`float32`, urutan `A–Z`).
- **Inferensi Tanpa Training Ulang:** Cukup clone repo ini (model ONNX sudah tersedia di `models/signlite_bisindo.onnx`) dan jalankan backend FastAPI atau skrip Python ONNX Runtime (resep lengkap di [`models/README.md`](models/README.md) dan [`docs/id/model_card.md`](docs/id/model_card.md)).

## 29. Kemampuan Backend dan API (`backend/app/`)
Layanan FastAPI modular (`backend.app.main:app`, Swagger UI di `http://127.0.0.1:8000/docs`):
- `GET /api/health` — Status model, jumlah kelas, *execution provider*, latensi *warm-up*, dan *uptime*.
- `GET /api/metadata` — Metadata champion, kebijakan `gesture_policy.json`, 8 sampel *held-out*, dan `leakage_audit.json`.
- `GET /api/reports` — Agregasi seluruh laporan CSV/JSON di `reports/` dan daftar gambar di `assets/plots/`.
- `POST /api/predict/image` — Upload gambar (`multipart/form-data`) dengan opsi `roi_crop` & `roi_ratio`.
- `POST /api/predict/frame` — Prediksi frame base64 JSON (fallback HTTP untuk live webcam).
- `GET /api/predict/sample/{sample_id}` — Inferensi langsung sampel *held-out* (`SIGN-81-001` s/d `SIGN-81-008`).
- `POST /api/predict/video` — Dekode video via OpenCV (`sample_fps`, `conf_floor`) + *temporal smoothing* menjadi transkrip & timeline.
- `WS /ws/live` — Streaming WebSocket berlatensi rendah dengan `TemporalSmoother` per-koneksi dan aksi `reset`.

## 30. Frontend dan Alur Pengguna (`frontend/`)
Aplikasi React 18 + TypeScript + Vite (`http://localhost:5173/`) dengan 4 tab terintegrasi ke backend nyata melalui Vite proxy (`/api`, `/ws`, `/samples`, `/plots`):
1. **Live Webcam (`WebcamStudioPage.tsx`):** Stream WebSocket dengan fallback HTTP otomatis, *mirror preview* hanya di tampilan (piksel model tidak dibalik), panduan kotak ROI, slider *Confidence Floor* & *Cooldown*, *Temporal Stability Lock*, matriks aktivasi 26 huruf, serta composer transkrip (Speak TTS, Copy, Export `.txt`).
2. **Image & Held-Out Samples (`ImageInspectorPage.tsx`):** *Drag-and-drop* foto + galeri 8 sampel *held-out* dengan verifikasi `EXACT MATCH` dan distribusi Top-5.
3. **Video Decoder (`VideoAnalyzerPage.tsx`):** *Drag-and-drop* `.mp4/.webm` + pemutar video + timeline deteksi per detik.
4. **Model & Data Audit (`AuditDashboardPage.tsx`):** Ringkasan MD5 overlap, tabel 5 model, F1 per huruf A–Z, tautan dataset Kaggle, dan galeri plot evaluasi.

## 31. Struktur Repository Aktual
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
│   └── sample_images/              # 8 sampel uji held-out (.jpg)
├── reports/
│   ├── README.md
│   └── (*.json, *.csv audit & hasil eksperimen)
├── assets/
│   ├── README.md
│   ├── plots/                      # 01_dataset_overview.png, 02_learning_curves.png, 03_test_evaluation.png
│   ├── examples/.gitkeep
│   ├── screenshots/.gitkeep
│   └── diagrams/inference_pipeline.mmd
├── backend/
│   ├── README.md
│   ├── AGENTS.md
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes/             # health.py, inference.py, reports.py
│   │   ├── core/                   # config.py
│   │   ├── inference/              # onnx_engine.py, smoother.py
│   │   ├── schemas/                # prediction.py
│   │   └── services/               # prediction_service.py, report_service.py
│   └── tests/                      # test_api.py
├── frontend/
│   ├── README.md
│   ├── AGENTS.md
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── index.html
│   ├── public/.gitkeep
│   └── src/
│       ├── App.tsx
│       ├── main.tsx
│       ├── components/             # Icons.tsx
│       ├── pages/                  # WebcamStudioPage, ImageInspectorPage, VideoAnalyzerPage, AuditDashboardPage
│       ├── hooks/                  # useSpeech.ts
│       ├── services/               # apiClient.ts
│       ├── types/                  # api.ts
│       └── styles/                 # main.css
├── docs/
│   ├── README.md
│   ├── id/                         # 11 dokumen lengkap Bahasa Indonesia
│   └── en/                         # 11 dokumen lengkap English
└── scripts/
    ├── README.md
    └── run_local.ps1
```

## 32. Persyaratan Perangkat Keras dan Lunak
- **OS:** Windows 10/11 (PowerShell 5.1/7), Linux, atau macOS.
- **Python:** 3.10+ (terverifikasi pada **Python 3.11.9** Windows x64).
- **Node.js & npm:** Node.js 18+ dan npm 9+.
- **Inferensi Lokal:** CPU standar (RAM minimal 4 GB, tanpa GPU).
- **Retraining (Opsional):** Kaggle GPU Tesla T4 (15 GB VRAM) + Internet ON.

## 33. Instalasi dan Penyiapan Lingkungan (Windows PowerShell)
```powershell
git clone https://github.com/MENSTRUE/signlite-bisindo.git
Set-Location signlite-bisindo

# 1. Buat & aktifkan virtualenv Python lalu pasang dependensi backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt

# 2. Pasang dependensi frontend
Set-Location frontend
npm install
Set-Location ..

# 3. (Opsional) Salin template konfigurasi environment
Copy-Item .env.example .env
```

## 34. Cara Menjalankan dan Contoh Perintah
```powershell
# Cara tercepat (membuka Backend :8000 & Frontend :5173 di 2 jendela PowerShell)
.\scripts\run_local.ps1
```
Atau jalankan secara manual di dua terminal terpisah:
```powershell
# Terminal 1 — FastAPI Backend (:8000)
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Terminal 2 — Vite React/TS Frontend (:5173)
Set-Location frontend
npm run dev
```
Verifikasi endpoint cepat lewat PowerShell:
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
Invoke-RestMethod http://127.0.0.1:8000/api/predict/sample/SIGN-81-002
```

## 35. Pengujian End-to-End
```powershell
# 1. Unit & API test backend (menggunakan model ONNX asli)
.\.venv\Scripts\Activate.ps1
python -m pytest -v

# 2. Validasi strict TypeScript & production bundle frontend
Set-Location frontend
npm run build
Set-Location ..
```
- **Terverifikasi Lulus:** `backend/tests/test_api.py` (`2 passed` pada `/api/health`, `/api/metadata`, `/api/reports`, `/api/predict/sample/{id}`, `/api/predict/image`), `npm run build` (`0 error`), dan uji browser langsung pada sampel `SIGN-81-002` (`D`, 96,78%, `EXACT MATCH`) serta `SIGN-81-003` (`G`, 96,87%, `EXACT MATCH`).
- **Belum Diuji Otomatis:** Pengujian otomatis `WS /ws/live` dan `POST /api/predict/video` dengan file video `.mp4` nyata.

## 36. Reproducibility, Backup & Disaster Recovery
- **Seed & Determinisme:** `SEED = 42` dikunci penuh; rincian lengkap ada di [`docs/id/reproducibility.md`](docs/id/reproducibility.md).
- **Verifikasi Checksum SHA-256 Lokal:**
  ```powershell
  Get-FileHash .\models\signlite_bisindo.onnx -Algorithm SHA256
  Get-Content .\reports\artifact_manifest.json | ConvertFrom-Json | Where-Object { $_.path -eq "models/signlite_bisindo.onnx" }
  ```
- **Pemulihan Proyek (Disaster Recovery):** Kode, model ONNX (`5,9 MB`), seluruh laporan audit, dan notebook asli tersimpan di GitHub (`MENSTRUE/signlite-bisindo`). Jika laptop rusak/hilang, proyek dapat dipulihkan dan langsung dijalankan untuk inferensi hanya dengan `git clone` tanpa perlu training ulang. Untuk training ulang penuh, unduh kembali 4 dataset Kaggle pada Bagian 13 dan jalankan `notebooks/day81_signlite_bisindo.ipynb`.

## 37. Kesiapan Deployment dan Panduan
- **Kesiapan Saat Ini:** Siap untuk demo lokal dan evaluasi portofolio; **belum** dikemas sebagai kontainer Docker atau *production cloud service*.
- **Panduan Produksi:** Sajikan `frontend/dist/` dan reverse-proxy `/api`, `/ws`, `/samples`, `/plots` ke `uvicorn backend.app.main:app` di belakang Nginx/Caddy dengan **HTTPS wajib** (browser memblokir `getUserMedia` pada origin non-HTTPS selain `localhost`). Detail di [`docs/id/deployment.md`](docs/id/deployment.md).

## 38. Keamanan, Privasi, dan Penanganan Data
- Seluruh pemrosesan frame kamera, foto unggahan, dan video dilakukan **100% lokal**; tidak ada data visual pengguna yang dikirim ke layanan pihak ketiga.
- File video unggahan hanya disimpan sementara di *OS temp file* dan langsung dihapus dalam blok `finally` setelah analisis selesai.
- Validasi payload ketat melalui Pydantic v2 (`backend/app/schemas/prediction.py`) dan pembatasan CORS dapat diatur via `.env`.

## 39. Keterbatasan yang Diketahui
1. **Domain Shift pada Live Webcam:** Model dilatih pada foto *close-up* tangan berlatar polos sehingga sensitif terhadap latar ruangan ramai, jarak tangan terlalu jauh, dan variasi pencahayaan.
2. **Potensi Near-Duplicate Lintas Split:** Frame berurutan tanpa metadata *signer-ID* dapat membuat metrik *held-out* lebih optimistis daripada akurasi dunia nyata.
3. **Abjad Statis Saja:** Belum mendukung isyarat kata dinamis berbasis gerakan sekuensial maupun SIBI 1-tangan.
4. **Cakupan Test Belum 100%:** Endpoint video dan WebSocket belum memiliki *automated test case* di `backend/tests/`.

Detail lengkap di [`docs/id/limitations.md`](docs/id/limitations.md).

## 40. Batas Klaim (Claim Boundaries)
- **Yang Diklaim (Berbasis Bukti):** 0 overlap MD5 eksak, 99,87% Macro-F1 pada 1.591 gambar *held-out*, paritas ONNX CPU `8,34e-06`, latensi CPU median `1,59 ms` (Kaggle) / `2,034 ms` *warm-up* lokal, serta aplikasi Full-Stack berjalan nyata.
- **Yang TIDAK Diklaim:** Akurasi 99,87% pada sembarang webcam ruangan tak terlihat, kesiapan produksi klinis/aksesibilitas tersertifikasi, maupun keandalan *cross-signer* tanpa pengujian dataset eksternal terpisah.

## 41. Roadmap dan Prioritas Peningkatan
- **Prioritas 1 (Tinggi):** Integrasi *hand detector / auto-cropper* (MediaPipe Hands atau YOLO-Hand) sebelum inferensi `mobilenet_v3_small` untuk memangkas *background domain shift*.
- **Prioritas 2 (Tinggi):** Tambah *automated pytest* untuk `POST /api/predict/video` dan `WS /ws/live`, serta unggah tangkapan layar aplikasi nyata ke `assets/screenshots/`.
- **Prioritas 3 (Menengah):** Evaluasi eksternal lintas ruangan/penandatangan (*group-disjoint by signer_id*) dan uji kalibrasi kepercayaan (*temperature scaling*).
- **Prioritas 4 (Lanjutan):** Pengemasan Docker + kuantisasi INT8 untuk perangkat *edge* (Android/Raspberry Pi).

## 42. Troubleshooting Singkat
- **`API OFFLINE (:8000)`:** Pastikan terminal backend menjalankan `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000` (bukan `backend.main:app` dari struktur lama).
- **Kamera ditolak / hitam:** Izinkan akses kamera di browser dan pastikan aplikasi lain (OBS/Zoom/Teams) tidak mengunci webcam.
- **Prediksi webcam berubah-ubah:** Dekatkan kedua tangan ke dalam kotak ROI hijau dengan latar polos & terang, naikkan *Confidence Floor* ke `75%–85%`.
Panduan lengkap: [`docs/id/troubleshooting.md`](docs/id/troubleshooting.md).

## 43. FAQ
- **Mengapa SIBI dikeluarkan?** BISINDO memakai 2 tangan, sedangkan SIBI memakai 1 tangan untuk huruf yang sama; pencampuran merusak makna label.
- **Mengapa file `.pt` tidak ikut di-push ke GitHub?** Checkpoint PyTorch berukuran besar hanya diperlukan untuk training; produksi CPU hanya membutuhkan `models/signlite_bisindo.onnx` (`5,9 MB`).
- **Apakah TTS membutuhkan internet?** Tidak, memakai `window.speechSynthesis` bawaan browser lokal.

## 44. Lisensi dan Atribusi Pihak Ketiga
- **Kode Sumber:** [MIT License](LICENSE).
- **Backbone Pretrained:** `MobileNetV3-Small` dari `torchvision` (BSD-3-Clause).
- **Runtime & Framework:** FastAPI (MIT), ONNX Runtime (MIT), React (MIT), Vite (MIT), OpenCV (Apache 2.0).
- **Dataset:** Agung Ma'ruf, Meisya Vira, LEMLITBANG (CC BY 4.0), dan Alfarizy29 di Kaggle.

## 45. Referensi dan Dokumentasi Tambahan
- **Dokumentasi Detail (Bahasa Indonesia):** [`docs/id/README.md`](docs/id/README.md) · [Dataset Card](docs/id/dataset_provenance.md) · [Model Card](docs/id/model_card.md) · [Methodology](docs/id/methodology.md) · [Experiments](docs/id/experiments.md) · [Evaluation](docs/id/evaluation.md) · [Architecture](docs/id/architecture.md) · [Reproducibility & DR](docs/id/reproducibility.md) · [Deployment](docs/id/deployment.md) · [Limitations](docs/id/limitations.md) · [Troubleshooting](docs/id/troubleshooting.md)
- **Detailed Documentation (English):** [`docs/en/README.md`](docs/en/README.md) · [Dataset Provenance](docs/en/dataset_provenance.md) · [Model Card](docs/en/model_card.md) · [Methodology](docs/en/methodology.md) · [Experiments](docs/en/experiments.md) · [Evaluation](docs/en/evaluation.md) · [Architecture](docs/en/architecture.md) · [Reproducibility & DR](docs/en/reproducibility.md) · [Deployment](docs/en/deployment.md) · [Limitations](docs/en/limitations.md) · [Troubleshooting](docs/en/troubleshooting.md)
- **Referensi Ilmiah:**
  1. Howard, A., et al. (2019). *Searching for MobileNetV3*. ICCV 2019.
  2. He, K., et al. (2016). *Deep Residual Learning for Image Recognition*. CVPR 2016.
  3. ONNX Runtime Developers (2021). *ONNX Runtime: Cross-Platform, High Performance ML Inferencing Accelerator*.
