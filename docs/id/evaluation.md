# Evaluasi Model & Analisis Kesalahan — SignLite BISINDO

## 1. Protokol Evaluasi
- **Pemisahan Ketat:** Seluruh pemilihan arsitektur dan *checkpoint* terbaik (`best_state`) dilakukan murni pada **Validation Split** (`n = 1,591`).
- **Held-Out Test 1 Kali:** Split **Test** (`n = 1,591`, `0` overlap MD5 dengan train/val) dievaluasi tepat **satu kali** setelah champion `mobilenet_v3_small` dikunci.
- **Ketidakpastian Statistik:** Interval kepercayaan 95% (95% CI) untuk Macro-F1 dihitung via *non-parametric bootstrap* sebanyak 300 *resample* (`SEED = 42`).

## 2. Ringkasan Metrik Held-Out Test (`reports/test_metrics.json`)
| Metrik | Nilai | Catatan |
| :--- | :---: | :--- |
| Sample Count (`n`) | `1,591` | 15% dari 10.606 gambar BISINDO unik |
| Macro-F1 | **`0.998737` (99,87%)** | Bobot sama rata pada 26 huruf A–Z |
| Macro-F1 95% Bootstrap CI | **`0.996646 – 1.000000`** | Rentang sempit mencerminkan konsistensi in-domain |
| Accuracy | **`0.998743` (99,87%)** | 1.589 benar, **2 salah** |
| Balanced Accuracy | **`0.998726` (99,87%)** | Rata-rata *recall* 26 kelas |
| Top-3 Accuracy | **`1.000000` (100,00%)** | Kelas benar selalu masuk 3 tebakan teratas |

## 3. Confusion Matrix & Performa Per-Kelas
![Confusion Matrix dan F1 Per-Huruf](../../assets/plots/03_test_evaluation.png)

- **Artefak Rincian Lokal:** Tabel lengkap *precision*, *recall*, *F1*, dan *support* masing-masing huruf A–Z tersimpan di `reports/test_per_class_metrics.csv`, dan langsung dirender secara visual pada tab **Model & Data Audit** di aplikasi web.
- **Catatan Audit Transparan:** Angka numerik eksak per baris dari `test_per_class_metrics.csv` dan nama 2 file kesalahan di `reports/test_errors_top.csv` tersedia pada file CSV di repository lokal (tidak tercetak baris demi baris di log konsol Kaggle). Untuk menginspeksi 2 kasus salah secara langsung di PowerShell:
  ```powershell
  Import-Csv .\reports\test_errors_top.csv | Format-Table -AutoSize
  Import-Csv .\reports\test_per_class_metrics.csv | Sort-Object {[double]$_.f1} | Select-Object -First 10 | Format-Table -AutoSize
  ```

## 4. Verifikasi Integrasi Inferensi Nyata (Aplikasi Lokal)
Selain evaluasi batch offline di Kaggle, model ONNX telah diuji langsung melalui backend FastAPI + frontend React pada mesin lokal Windows:
- `python -m pytest -v`: **2/2 PASSED** (`test_health_metadata_and_reports` & `test_predict_sample_and_image_upload`).
- Uji sampel *held-out* di browser:
  - `SIGN-81-002` (Ground Truth `D`) -> Prediksi **`D`** (`96,78%`, **`EXACT MATCH`**).
  - `SIGN-81-003` (Ground Truth `G`) -> Prediksi **`G`** (`96,87%`, latensi `4,66 ms`, **`EXACT MATCH`**).

## 5. Interpretasi Ilmiah yang Jujur
Skor `99,87%` membuktikan kapasitas representasi `mobilenet_v3_small` sangat kuat pada distribusi gambar dataset BISINDO publik. Namun, karena data sumber tidak memiliki *signer-ID split* dan didominasi *close-up* berlatar seragam, angka tersebut adalah **metrik in-domain**, bukan jaminan akurasi identik pada kamera webcam bebas di ruangan tak dikenal.
