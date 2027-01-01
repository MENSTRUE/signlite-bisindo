# Dokumentasi Teknis Lengkap — Bahasa Indonesia (`docs/id/`)

Selamat datang di pusat dokumentasi Bahasa Indonesia untuk **SignLite BISINDO (Day 81 / 100)**. Seluruh angka, jalur file, dan status fitur di sini diaudit langsung terhadap repository aktual [`MENSTRUE/signlite-bisindo`](https://github.com/MENSTRUE/signlite-bisindo.git).

## Daftar Dokumen
1. [Dataset Provenance & Dataset Card](dataset_provenance.md) — Tautan asli 4 dataset Kaggle, pemisahan BISINDO vs SIBI, lisensi, penyimpanan, dan cara memperoleh kembali.
2. [Methodology](methodology.md) — Alur penelitian, *preprocessing*, augmentasi, arsitektur, pelatihan, dan kebijakan *temporal smoothing*.
3. [Experiments](experiments.md) — Baseline, perbandingan 5 model, dinamika training per epoch, dan alasan pemilihan champion.
4. [Model Card](model_card.md) — Tujuan penggunaan, kontrak input/output ONNX, metrik, bias, batasan keamanan, dan inferensi tanpa training ulang.
5. [Evaluation](evaluation.md) — Split 70/15/15, seleksi validasi, evaluasi *held-out* 1 kali, 95% CI, visualisasi plot, dan analisis kesalahan.
6. [Limitations](limitations.md) — Keterbatasan teknis, *domain shift* webcam, risiko *near-duplicate*, batas klaim, dan prioritas perbaikan.
7. [Architecture](architecture.md) — Diagram sistem, modul backend/frontend, kontrak REST & WebSocket, serta aliran data.
8. [Reproducibility, Backup & Disaster Recovery](reproducibility.md) — Lingkungan, seed, eksekusi Kaggle, verifikasi SHA-256, backup, dan skenario pemulihan total proyek.
9. [Deployment](deployment.md) — Konfigurasi lokal vs produksi, `.env`, syarat HTTPS untuk webcam, keamanan, dan *readiness checklist*.
10. [Troubleshooting](troubleshooting.md) — Gejala error umum, penyebab, langkah pemeriksaan PowerShell, solusi, dan verifikasi.
11. [Audit Dokumentasi & Quality Gate](audit_dokumentasi.md) — Matriks klaim-bukti, status PASS/FAIL/UNKNOWN, dan hal yang belum terverifikasi.

> Versi bahasa Inggris dengan cakupan dan kedalaman setara tersedia di [`../en/README.md`](../en/README.md).
