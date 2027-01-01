# Keterbatasan, Risiko & Batas Klaim — SignLite BISINDO

## 1. Keterbatasan Penelitian & Data
1. **Near-Duplicate Lintas Split (Terbukti):** `dataset_81_1` sudah berisi file `flip*`, `rotate*`, dan `augmented_image*`. Pada 5 split simulasi, 62,3–64,0% gambar test punya kembaran di train (korelasi > 0,98), dan *nearest neighbour* thumbnail 32x32 tanpa model mencapai 91,1–92,5%. Skor 99,87% karena itu kemungkinan besar terlalu optimistis. Sumber: `reports/near_duplicate_audit.json`.
2. **Generalisasi Belum Diukur:** Tidak ada `signer_id`/`session_id` di sumber dan tidak ada uji eksternal. Webcam teramati kurang stabil, tetapi belum diukur.
3. **Klasifikasi Statis 26 Huruf Saja:** Model tidak memproses dimensi temporal gerakan untuk kata/frasa BISINDO dinamis dan tidak mengenali abjad SIBI 1-tangan.
4. **Tanpa Detektor Tangan Otomatis:** Aplikasi mengandalkan ROI statis di tengah layar (`76%`).
5. **Klaim Kiralitas Gugur:** Pipeline tidak memakai *horizontal flip*, tetapi 99,64% file `flip*` bawaan adalah cermin file lain. Dalam uji kecil, 8 dari 8 sampel yang dicerminkan tetap ditebak dengan label semula.

## 2. Keterbatasan Implementasi & Pengujian Aplikasi
- `POST /api/predict/frame`, `POST /api/predict/video`, dan `WS /ws/live` sudah diuji manual lewat `TestClient`, tetapi **belum memiliki tes otomatis**. Video baru diuji dengan klip sintetis, bukan rekaman BISINDO nyata.
- Huruf yang ditahan terkunci berulang setiap *cooldown* selesai: klip 3 detik per huruf A, D, G menghasilkan `AADDDGGG`.
- Analisis video berhenti setelah 150 frame tersampel (±50 detik pada 3 fps) tanpa pemberitahuan.
- Mode gambar selalu mengembalikan huruf walau confidence rendah; fallback HTTP webcam tidak menjalankan *smoothing*.
- Backend tidak memuat `.env` otomatis, sehingga CORS bawaan adalah `*`. Tidak ada autentikasi atau batas ukuran unggahan.
- Kualitas suara TTS lokal (`window.speechSynthesis`) bergantung pada paket bahasa Windows/browser masing-masing pengguna.
- Belum tersedia Dockerfile atau pipeline CI/CD GitHub Actions.

## 3. Batas Klaim (Claim Boundaries)
| Dimensi | Terverifikasi (Boleh Diklaim) | Tidak Terverifikasi / Dilarang Diklaim |
| :--- | :--- | :--- |
| **Leakage** | 0 duplikat MD5 eksak lintas split | "Zero leakage", 0 *near-duplicate*, atau *cross-signer disjoint* |
| **Akurasi** | 99,87% Macro-F1 *in-domain* pada split notebook (`n = 1.591`), selalu disertai catatan near-duplicate | 99,87% sebagai akurasi webcam atau dunia nyata |
| **Inference** | ONNX CPU parity `8,34e-06`, latensi `1,59 ms` (Kaggle) / `2,034 ms` warm-up lokal | Kinerja kalibrasi probabilitas pada input *out-of-distribution* |
| **Status Produk** | Prototipe riset & studio lokal berfungsi nyata | Produk medis/aksesibilitas tersertifikasi siap produksi publik |

## 4. Prioritas Perbaikan Terukur
1. **P1 — Group Split & Latih Ulang:** Satukan semua turunan satu foto dalam split yang sama, lalu laporkan skor barunya.
2. **P2 — Evaluasi Eksternal:** Rekam penandatangan dan ruangan baru.
3. **P3 — Tes Otomatis:** `/ws/live`, `/api/predict/frame`, `/api/predict/video`, dan UI.
4. **P4 — Detektor Tangan, Kalibrasi & Kelas `no-hand`:** Agar webcam tidak dipaksa menebak huruf.
