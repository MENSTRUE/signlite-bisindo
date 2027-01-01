# Audit Dokumentasi & Quality Gate — SignLite BISINDO

- **Tanggal:** 2 Januari 2027 · **Commit yang diaudit:** `ed50cf9bf3e9738606f93ca953a2bcf4d82244d6` (`main`)
- **Standar:** [MENSTRUE/documentation](https://github.com/MENSTRUE/documentation)
- **Lingkungan uji:** klon bersih Linux (Python 3.13.18, Node 22.24.0), ditambah folder proyek dan arsip dataset di komputer pemilik (hanya dibaca)
- **Perubahan kode aplikasi:** tidak ada. File baru non-dokumen hanya `scripts/audit_near_duplicates.py` dan keluarannya, `reports/near_duplicate_audit.json`.

## 1. Kesimpulan
Inferensi **bisa dipulihkan** dari GitHub tanpa training ulang. Skor 99,87% **tidak boleh dibaca sebagai akurasi dunia nyata** karena split mengandung near-duplicate. Training ulang dan backup kedua **belum terverifikasi**.

## 2. Matriks Klaim dan Bukti
| Klaim | Bukti | Status | Risiko |
| :--- | :--- | :--- | :--- |
| 99,87% Macro-F1, `n = 1.591` | `reports/test_metrics.json`, notebook Cell 8 | Terverifikasi dari artefak; tidak dihitung ulang | Tinggi: dipengaruhi near-duplicate |
| 0 overlap MD5; 1.514 duplikat; 10.606 unik | `reports/leakage_audit.json`; dihitung ulang dari arsip | Terverifikasi | Rendah |
| Split bebas kebocoran visual | `reports/near_duplicate_audit.json` | **Terbantah** | Tinggi |
| Data latih *chirality-safe* | 99,64% file `flip*` adalah cermin file lain | **Terbantah** | Sedang |
| Champion dipilih dari validasi | Notebook Cell 6, `reports/validation_selection.json` | Terverifikasi | Sedang: validasi juga terdampak near-duplicate |
| Paritas ONNX `8,34e-06` | `reports/onnx_validation.json` | Terverifikasi dari artefak | Rendah |
| Latensi 1,59 ms | `reports/onnx_validation.json` | Hanya di CPU Kaggle, inferensi saja | Sedang: satu permintaan di laptop 72,75 ms |
| REST API, video, dan WebSocket berjalan | Uji `TestClient` 2 Jan 2027 | Terverifikasi; sebagian belum di `pytest` | Sedang |
| `.env` mengatur CORS | `backend/app/core/config.py:20-25` | **Terbantah** tanpa `--env-file` | Sedang |
| Akurasi webcam | Tidak ada data uji | Belum ada | Tinggi |
| Lisensi dataset primer | Tidak tercatat | Belum terverifikasi | Tinggi untuk redistribusi |

## 3. Quality Gate
| Pemeriksaan | Status | Bukti |
| :--- | :--- | :--- |
| Repo, branch, commit teridentifikasi | PASS | `main` @ `ed50cf9` |
| README sesuai implementasi | PASS | Klaim yang keliru sudah dikoreksi pada audit ini |
| Semua command instalasi telah dicoba | UNKNOWN | Instalasi, tes, dan build lulus di Linux; padanan PowerShell di Windows bersih dan perintah backup belum dicoba |
| API, UI, atau aplikasi memiliki smoke test | PASS | `pytest` 2 passed; build 0 error; UI tanpa tes otomatis |
| Provenance, versi, dan lisensi dataset tercatat | FAIL | URL ada; versi, tanggal akses, dan tiga lisensi belum diketahui |
| Dataset tersedia lokal dan di backup kedua | UNKNOWN | Lokal PASS; backup kedua tidak terbukti |
| Cleaning, leakage, dan split terdokumentasi | PASS | Termasuk kelemahan split |
| Checkpoint ditemukan atau URL terverifikasi | PASS | ONNX di Git; `.pt` lokal |
| SHA-256, class mapping, dan preprocessing benar | PASS | 33/33 artefak cocok |
| Inference dari checkpoint pulih terbukti bekerja | PASS | Klon bersih: 8/8 sampel benar |
| Validasi, held-out, dan eksternal terpisah | PASS | Evaluasi eksternal dinyatakan belum ada |
| Batasan risiko dan domain shift tertulis | PASS | [`limitations.md`](limitations.md) |
| Secret / data privat tidak bocor | PASS | Tidak ditemukan pada file terlacak; riwayat Git lama tidak dipindai |
| Tautan internal dan visual valid | PASS | Diperiksa dengan skrip; tautan eksternal tidak semuanya diuji |
| Git diff ditinjau sebelum publikasi | UNKNOWN | Tugas pemilik sebelum commit |

**Status rilis:** *Recoverable* untuk inferensi: **ya**. *Reproducible* untuk training: **belum terbukti**. *Documentation ready*: **belum**, sampai lisensi dan versi dataset dicatat.

## 4. Temuan pada Kode (Tidak Diubah)
1. `backend/app/core/config.py` tidak memuat `.env`; CORS bawaan `*` dengan `allow_credentials=True`.
2. `smoother.py` menyimpan `last_emitted_label` tetapi tidak memakainya untuk mencegah huruf berulang.
3. `WebcamStudioPage.tsx`: bila WebSocket putus saat satu frame masih menunggu balasan, `inFlightRef` tampaknya tetap `true` sehingga fallback HTTP berhenti. Ini dibaca dari kode, **belum direproduksi**.
4. Unggahan gambar dan video dibaca penuh ke memori tanpa batas ukuran.
5. Teks footer dan label "zero-leakage" di aplikasi masih memakai klaim lama.

## 5. Belum Terverifikasi dan yang Diperlukan
| Hal | Yang diperlukan |
| :--- | :--- |
| Lisensi, versi, tanggal unduh dataset | Buka halaman Kaggle saat login, lalu isi registri |
| Backup kedua | Salin dua ZIP ke perangkat lain dan cocokkan hash |
| Skor tanpa kebocoran | *Group split* dan training ulang |
| Akurasi webcam/video | Rekaman berlabel dari penandatangan dan ruangan baru |
| Load checkpoint `.pt` | Jalankan di lingkungan PyTorch 2.11 |
| Instalasi di Windows baru | Jalankan Skenario A di [`reproducibility.md`](reproducibility.md) |
