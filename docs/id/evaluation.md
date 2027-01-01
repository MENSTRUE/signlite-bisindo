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
| Macro-F1 95% Bootstrap CI | **`0.996646 – 1.000000`** | Hanya ketidakpastian sampling; tidak mencakup bias near-duplicate |
| Accuracy | **`0.998743` (99,87%)** | 1.589 benar, **2 salah** |
| Balanced Accuracy | **`0.998726` (99,87%)** | Rata-rata *recall* 26 kelas |
| Top-3 Accuracy | **`1.000000` (100,00%)** | Kelas benar selalu masuk 3 tebakan teratas |

## 3. Confusion Matrix & Performa Per-Kelas
![Confusion Matrix dan F1 Per-Huruf](../../assets/plots/03_test_evaluation.png)

- **Artefak Rincian Lokal:** Tabel lengkap *precision*, *recall*, *F1*, dan *support* masing-masing huruf A–Z tersimpan di `reports/test_per_class_metrics.csv`, dan langsung dirender secara visual pada tab **Model & Data Audit** di aplikasi web.
- **Kelas dengan F1 di bawah 1,00:** `U` 0,9913, `R` 0,9916, `J` 0,9920, `V` 0,9922; 22 huruf lain 1,0000.
- **Dua kesalahan (`reports/test_errors_top.csv`):**

  | File | Sumber | Label | Prediksi | Confidence |
  | :--- | :--- | :---: | :---: | :---: |
  | `rotate119.jpg` | `dataset_81_1` | U | V | 0,5295 |
  | `rotate123.jpg` | `dataset_81_1` | J | R | 0,2493 |

  Untuk memeriksanya sendiri:
  ```powershell
  Import-Csv .\reports\test_errors_top.csv | Format-Table -AutoSize
  Import-Csv .\reports\test_per_class_metrics.csv | Sort-Object {[double]$_.f1} | Select-Object -First 10 | Format-Table -AutoSize
  ```

## 4. Verifikasi Integrasi Inferensi Nyata (Aplikasi Lokal)
Selain evaluasi batch offline di Kaggle, model ONNX telah diuji langsung melalui backend FastAPI + frontend React pada mesin lokal Windows:
- `python -m pytest -v`: **2/2 PASSED** di Windows dan di klon bersih Linux (2 Jan 2027).
- Delapan sampel `SIGN-81-001`..`008` di klon bersih: **8/8 benar**, confidence 93,69–96,87%.
- Uji sampel *held-out* di browser:
  - `SIGN-81-002` (Ground Truth `D`) -> Prediksi **`D`** (`96,78%`, **`EXACT MATCH`**).
  - `SIGN-81-003` (Ground Truth `G`) -> Prediksi **`G`** (`96,87%`, latensi `4,66 ms`, **`EXACT MATCH`**).

## 5. Interpretasi Ilmiah yang Jujur
Skor `99,87%` sah sebagai hasil pada split notebook, tetapi **bukan bukti generalisasi**. Audit `reports/near_duplicate_audit.json` menemukan bahwa pada split simulasi dengan prosedur yang sama, 62,3–64,0% gambar test punya kembaran nyaris identik di train, dan pencocokan thumbnail 32x32 tanpa model sudah mencapai 91,1–92,5%. Tambahan model di atas patokan itu jauh lebih kecil daripada yang terkesan dari baseline mayoritas 0,33%.

| Pertanyaan | Status |
| :--- | :--- |
| Skor pada split notebook | 99,87% Macro-F1 |
| Skor dengan *group split* | **Belum dievaluasi** |
| Skor pada penandatangan/ruangan baru | **Belum dievaluasi** |
| Akurasi webcam dan video nyata | **Belum dievaluasi** |
| Kalibrasi confidence | **Belum dievaluasi** |
