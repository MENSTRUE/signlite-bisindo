# Notebooks — Pipeline Eksperimen Kaggle (`notebooks/`)

Direktori ini menyimpan notebook eksperimen asli yang menghasilkan seluruh model, laporan audit, dan plot evaluasi proyek **SignLite BISINDO (Day 81)**.

## Inventaris Notebook
| File | Tujuan | Lingkungan Terverifikasi | Output Utama |
| :--- | :--- | :--- | :--- |
| [`day81_signlite_bisindo.ipynb`](day81_signlite_bisindo.ipynb) | Pipeline end-to-end: audit 4 dataset -> MD5 dedup -> 5-model benchmark -> 1x held-out test -> ONNX CPU export & parity -> ZIP manifest | Kaggle Notebook · GPU Tesla T4 · PyTorch `2.11.0+cu130` · ORT `1.32.0` | `/kaggle/working/day81_signlite_bisindo_artifacts.zip` (`52,46 MB`, 34 file) |

## Urutan Eksekusi Sel di Dalam Notebook
1. **Cell 1 — Environment & Reproducibility:** Instalasi `onnx`, `onnxruntime`, penguncian `SEED = 42` (`cudnn.deterministic = True`), dan definisi metadata 4 sumber dataset hulu.
2. **Cell 2 — Discovery & Audit BISINDO vs SIBI:** Pemindaian otomatis `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo`, mengaudit `12,120` foto primer BISINDO dan `4,195` foto sekunder SIBI (dikecualikan) ke `reports/auxiliary_sources_audit.json`.
3. **Cell 3 — Integrity, MD5 Deduplication & Split 70/15/15:** Verifikasi gambar PIL (`0` korup), hapus `1,514` duplikat eksak -> `10,606` unik -> split `7,424 / 1,591 / 1,591` dengan `assert total_overlap == 0`.
4. **Cell 4 — Plot 01:** Menghasilkan `assets/plots/01_dataset_overview.png`.
5. **Cell 5 — Preprocessing & Baselines:** Transformasi tanpa *horizontal flip* (data sumber sendiri sudah berisi file `flip*`) + evaluasi `baseline_majority` (0,33%) dan `rgb_patch_logreg` (74,91%).
6. **Cell 6 — Deep Learning Comparison:** Pelatihan `custom_light_cnn`, `mobilenet_v3_small`, dan `resnet18_transfer`; penguncian champion pada Validation Macro-F1 (`mobilenet_v3_small`, 99,94%).
7. **Cell 7 — Plot 02:** Menghasilkan `assets/plots/02_learning_curves.png`.
8. **Cell 8 — Single Held-Out Test Evaluation & Plot 03:** Evaluasi 1 kali pada 1.591 gambar uji (99,87% Macro-F1, 95% Bootstrap CI, 100% Top-3 Acc) + `assets/plots/03_test_evaluation.png`.
9. **Cell 9 — ONNX Opset 17 Export, Parity & Packaging:** Ekspor `models/signlite_bisindo.onnx` (`5,9 MB`), uji paritas (`8,34e-06`), benchmark latensi CPU (`1,59 ms`), ekspor 8 sampel uji, `gesture_policy.json`, SHA-256 manifest, dan arsip ZIP final.

## Panduan Menjalankan Ulang di Kaggle
1. Unggah atau impor `notebooks/day81_signlite_bisindo.ipynb` ke Kaggle Code.
2. Aktifkan **Accelerator: GPU T4 x2 / T4** dan **Internet: ON** (diperlukan untuk mengunduh bobot pretrained ImageNet dari `torchvision`).
3. Tambahkan input dataset `loliwibu/day-81-dataset` (atau susun ulang 4 folder dataset dari tautan di [`../docs/id/dataset_provenance.md`](../docs/id/dataset_provenance.md)).
4. Klik **Run All** dan unduh `/kaggle/working/day81_signlite_bisindo_artifacts.zip` dari tab Output.

## Batasan yang Diketahui
- Split dilakukan per gambar, bukan per kelompok foto, sehingga near-duplicate menyebar ke train dan test ([bukti](../reports/near_duplicate_audit.json)).
- Daftar file per split tidak diekspor, jadi split asli tidak dapat diperiksa ulang secara langsung.
- Judul "Zero-Leakage" di dalam notebook hanya berlaku untuk duplikat MD5 eksak. Notebook tidak diubah karena merupakan bukti eksekusi asli.
