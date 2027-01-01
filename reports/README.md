# Reports — Bukti Eksperimen & Audit Ilmiah (`reports/`)

Seluruh file JSON dan CSV di direktori ini, kecuali `near_duplicate_audit.json`, diekspor otomatis dari eksekusi nyata [`../notebooks/day81_signlite_bisindo.ipynb`](../notebooks/day81_signlite_bisindo.ipynb) di Kaggle dan menjadi *source of truth* bagi seluruh angka di dokumentasi maupun tab **Model & Data Audit** pada aplikasi web.

## Inventaris Laporan
| File | Kategori | Deskripsi & Cara Membaca |
| :--- | :--- | :--- |
| `auxiliary_sources_audit.json` | Provenance | Jumlah gambar, jumlah berlabel A–Z, dan peran 4 folder sumber (`dataset_81_1..4`) |
| `leakage_audit.json` | Leakage | Bukti penghapusan `1,514` duplikat MD5, ukuran split `7,424 / 1,591 / 1,591`, dan `cross_split_md5_overlap = 0` |
| `dataset_audit.json` | Dataset | Daftar 26 kelas, kontribusi per sumber, jumlah gambar per huruf, dan resolusi median |
| `split_summary.csv` | Split | Matriks jumlah sampel per huruf A–Z untuk masing-masing split `train`, `val`, dan `test` |
| `experiment_config.json` | Konfigurasi | `SEED = 42`, `img_size = 224`, `batch_size = 64`, `horizontal_flip_disabled_for_chirality = true`, dan URL sumber |
| `validation_comparison.csv` | Validasi | Perbandingan 5 model pada split validasi (`n = 1,591`): Macro-F1, Accuracy, Balanced Acc |
| `validation_selection.json` | Seleksi | Keputusan penguncian champion `mobilenet_v3_small` berdasarkan `val_macro_f1` |
| `history_custom_light_cnn.csv` | Training Log | Kurva loss & metrik validasi per epoch (12 epoch) |
| `history_mobilenet_v3_small.csv` | Training Log | Kurva loss & metrik validasi per epoch (12 epoch) |
| `history_resnet18_transfer.csv` | Training Log | Kurva loss & metrik validasi per epoch (10 epoch) |
| `test_metrics.json` | Held-Out Test | Skor final uji 1 kali (`n = 1,591`): Macro-F1 `99,87%`, 95% CI `99,66%–100%`, Top-3 `100%` |
| `test_per_class_metrics.csv` | Per-Kelas | Precision, Recall, F1, dan Support untuk masing-masing huruf `A–Z` di test set |
| `test_errors_top.csv` | Error Analysis | Daftar gambar yang salah prediksi pada test set (2 kasus dari 1.591 gambar) |
| `onnx_validation.json` | Export Audit | Versi IR/Opset, ukuran `5,9 MB`, paritas `8,34e-06`, dan latensi CPU (`1,59 ms` median) |
| `artifact_manifest.json` | Integritas | Daftar seluruh file artefak beserta ukuran byte dan checksum **SHA-256** |
| `near_duplicate_audit.json` | Leakage | Audit kembaran visual 2 Jan 2027, dihasilkan [`../scripts/audit_near_duplicates.py`](../scripts/audit_near_duplicates.py); memakai split simulasi dan tidak termasuk manifest Kaggle |

## Aturan Integritas
- Jangan pernah menyunting file di `reports/` secara manual.
- Jangan mencampur angka dari `validation_comparison.csv` (validasi) dengan `test_metrics.json` (*held-out test*).
