# Keterbatasan, Risiko & Batas Klaim — SignLite BISINDO

## 1. Keterbatasan Penelitian & Data
1. **Domain Shift pada Live Webcam (Kendala Teramati):** Dataset latih didominasi foto tangan jarak dekat (*close-up*) dengan latar polos. Saat pengguna memakai webcam laptop biasa (tubuh terlihat, latar kamar/meja ramai, pencahayaan tak merata), prediksi mentah mudah goyah—sebagaimana teramati langsung pada pengujian live lokal.
2. **Risiko Near-Duplicate & Session Leakage:** Penghapusan MD5 hanya menyingkirkan duplikat eksak (byte-identik). Frame video berurutan yang bergeser beberapa piksel dari penandatangan/sesi yang sama tetap bisa masuk ke split berbeda karena dataset hulu tidak menyediakan `signer_id`.
3. **Klasifikasi Statis 26 Huruf Saja:** Model tidak memproses dimensi temporal gerakan untuk kata/frasa BISINDO dinamis dan tidak mengenali abjad SIBI 1-tangan.
4. **Tanpa Detektor Tangan Otomatis:** Aplikasi mengandalkan panduan ROI statis di tengah layar (`76%`) alih-alih lokalisasi kotak tangan otomatis.

## 2. Keterbatasan Implementasi & Pengujian Aplikasi
- Endpoint `POST /api/predict/video` dan `WS /ws/live` sudah diimplementasikan, tetapi **belum memiliki unit test otomatis** di `backend/tests/test_api.py` dan fitur video belum diuji menggunakan rekaman `.mp4` BISINDO nyata.
- Kualitas suara TTS lokal (`window.speechSynthesis`) bergantung pada paket bahasa Windows/browser masing-masing pengguna.
- Belum tersedia Dockerfile atau pipeline CI/CD GitHub Actions.

## 3. Batas Klaim (Claim Boundaries)
| Dimensi | Terverifikasi (Boleh Diklaim) | Tidak Terverifikasi / Dilarang Diklaim |
| :--- | :--- | :--- |
| **Leakage** | 0 duplikat MD5 eksak lintas split | 0 *near-duplicate* atau *cross-signer disjoint* |
| **Akurasi** | 99,87% Macro-F1 & 100% Top-3 pada 1.591 gambar *held-out* | 99,87% akurasi pada sembarang webcam ruangan nyata |
| **Inference** | ONNX CPU parity `8,34e-06`, latensi `1,59 ms` (Kaggle) / `2,034 ms` warm-up lokal | Kinerja kalibrasi probabilitas pada input *out-of-distribution* |
| **Status Produk** | Prototipe riset & studio lokal berfungsi nyata | Produk medis/aksesibilitas tersertifikasi siap produksi publik |

## 4. Prioritas Perbaikan Terukur
1. **P1 — Hand ROI Detector:** Tambahkan detektor tangan (MediaPipe Hands / YOLO-Hand) sebelum klasifikasi untuk memotong area kedua tangan secara dinamis.
2. **P2 — Signer-Disjoint Evaluation Set:** Rekam dataset evaluasi eksternal multi-ruangan dari penandatangan baru untuk mengukur generalisasi sejati.
3. **P3 — Cakupan Test Penuh:** Tambahkan pengujian otomatis untuk WebSocket `/ws/live`, `/api/predict/video`, dan UI frontend.
4. **P4 — Kalibrasi & OOD Rejection:** Terapkan *temperature scaling* dan kelas `background / no-hand` agar webcam tidak memaksa prediksi huruf saat tidak ada tangan di frame.
