# AGENTS.md — Operational Engineering Rules for AI Coding Agents

Dokumen ini adalah kontrak operasional wajib bagi setiap coding agent (atau kontributor otomatis) yang memodifikasi repository **SignLite BISINDO (`day 81`)**.

## 1. Project Context & Objectives
- **Proyek:** SignLite BISINDO (Day 81 / 100 Days of Projects).
- **Tujuan:** Menyediakan klasifikasi 26 abjad BISINDO (2-tangan) berbasis ONNX Runtime CPU yang teraudit, dapat direproduksi, dan dapat dijalankan secara lokal via FastAPI + React/TypeScript.

## 2. Source-of-Truth Priority
Jika terjadi perbedaan informasi, ikuti hierarki kebenaran berikut:
1. **Artefak Eksekusi Nyata:** `models/signlite_bisindo.onnx`, `models/model_metadata.json`, `models/gesture_policy.json`, dan seluruh berkas JSON/CSV di `reports/`.
2. **Kode Produksi Aktual:** `backend/app/`, `frontend/src/`, dan `notebooks/day81_signlite_bisindo.ipynb`.
3. **Dokumentasi Root & Bilingual:** `README.md`, `docs/id/`, `docs/en/`, dan `README.md` tiap komponen.

## 3. Existing Repository Structure
Struktur root tetap: `notebooks/`, `models/`, `reports/`, `assets/`, `backend/`, `frontend/`, `docs/`, `scripts/` bersama berkas root `README.md`, `AGENTS.md`, `LICENSE`, `.gitignore`, dan `.env.example`.

## 4. Filesystem Invariants
- **DILARANG** menghapus atau mengganti nama folder utama di atas.
- **DILARANG** membuat folder `datasets/` di dalam repository Git.
- **DILARANG** menaruh skrip utilitas atau file kode aplikasi langsung di root (taruh di `scripts/`, `backend/app/`, atau `frontend/src/`).
- **DILARANG** membuat file kode atau notebook kosong demi memenuhi tampilan struktur. Gunakan `.gitkeep` hanya untuk folder aset/publik kosong yang perlu dilacak Git.

## 5. Before–Now–Next Discipline
Setiap pembaruan besar wajib memperbarui status `Before–Now–Next` di `README.md` secara jujur tanpa memindahkan fitur yang baru direncanakan ke status selesai.

## 6. Dataset Handling & Provenance
- Raw dataset tetap berada di luar Git (`D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` dan Kaggle input `loliwibu/day-81-dataset`).
- Pertahankan pemisahan ketat antara **BISINDO (2-tangan)** dan **SIBI (1-tangan)**. Dilarang mencampur dataset SIBI (`dataset_81_3`, `dataset_81_4`) ke training BISINDO tanpa membuat track/label terpisah.

## 7. Model & Checkpoint Integrity
- Jangan menimpa `models/signlite_bisindo.onnx`, `models/model_metadata.json`, atau `models/gesture_policy.json` kecuali setelah training/ekspor ulang yang tervalidasi.
- Urutan 26 kelas (`A–Z`, indeks `0–25`) tidak boleh diubah secara diam-diam.
- File checkpoint PyTorch (`models/*.pt`) wajib tetap di-ignore di `.gitignore`.

## 8. Experiment Reproducibility
- Pertahankan `SEED = 42` dan `cudnn.deterministic = True` di `notebooks/day81_signlite_bisindo.ipynb`.
- Jangan menonaktifkan atau memodifikasi pencatatan `reports/experiment_config.json` dan `reports/artifact_manifest.json`.

## 9. Leakage Prevention
- Deduplikasi MD5 wajib selalu dijalankan **sebelum** `train_test_split`.
- Assert `cross_split_md5_overlap == 0` tidak boleh dihapus.
- Pemilihan champion hanya boleh menggunakan metrik Validation; Held-Out Test hanya boleh dievaluasi 1 kali setelah champion dikunci.
- MD5 saja **tidak cukup**: dataset sumber berisi turunan `flip*`, `rotate*`, dan `augmented_image*`. Training berikutnya wajib memakai *group split* dan mengekspor daftar file per split.
- Dilarang menulis "zero leakage", "chirality-safe", atau 99,87% tanpa catatan near-duplicate sampai evaluasi *group split* tersedia.

## 10. Scientific Integrity
- Bedakan tegas: *implemented vs planned*, *verified vs assumed*, *validation vs test*, *inference success vs prediction correctness*, dan *research prototype vs production-ready*.
- Dilarang mengarang angka metrik, hash SHA-256, atau klaim akurasi webcam di luar bukti nyata. Jika tidak ada data, tulis `Belum terverifikasi` / `Not yet verified`.

## 11. Backend Coding Standards
Lihat aturan detail di [`backend/AGENTS.md`](backend/AGENTS.md).
- Entrypoint tunggal: `backend.app.main:app`.
- Pisahkan tanggung jawab: `api/routes/` (transport HTTP/WS), `services/` (orkestrasi), `inference/` (ONNX & smoother), `schemas/` (Pydantic v2), `core/` (konfigurasi).
- Dilarang melakukan *horizontal flip* pada *preprocessing* model.

## 12. Frontend Coding Standards
Lihat aturan detail di [`frontend/AGENTS.md`](frontend/AGENTS.md).
- Pusatkan panggilan API/WS di `frontend/src/services/apiClient.ts` dan tipe data di `frontend/src/types/api.ts`.
- Mirror CSS (`scaleX(-1)`) hanya boleh diterapkan pada elemen `<video>` tampilan, **bukan** pada `<canvas>` yang dikirim ke backend.
- Escape karakter spesial JSX (`&rarr;`, `&amp;`).

## 13. API Contracts
Perubahan skema pada `backend/app/schemas/prediction.py` wajib disinkronkan langsung dengan `frontend/src/types/api.ts`, `backend/tests/test_api.py`, dan `docs/{id,en}/architecture.md`.

## 14. Security & Privacy
- Jangan pernah menyimpan frame webcam atau foto pengguna secara permanen ke disk.
- File temp video wajib dihapus di blok `finally`.
- Jangan hardcode rahasia/token atau membuka `CORS_ORIGINS=*` pada deployment produksi publik.

## 15. Testing Requirements
- Setiap perubahan backend wajib lulus: `python -m pytest -v`.
- Setiap perubahan frontend wajib lulus: `npm run build` di `frontend/`.
- Jangan melaporkan fitur sebagai terverifikasi sebelum perintah uji nyata dijalankan dan lulus.

## 16. Documentation Synchronization
Perubahan endpoint, konfigurasi `.env.example`, dependensi, atau struktur folder wajib segera disinkronkan pada `README.md`, README komponen terkait, dan `docs/{id,en}/`.

## 17. Bilingual Documentation Rules
`docs/id/` (Bahasa Indonesia) dan `docs/en/` (English) harus memiliki daftar file, struktur, angka metrik, dan tingkat kedalaman yang **setara**. Jangan membiarkan salah satu bahasa hanya menjadi ringkasan pendek.

## 18. Asset & Evidence Rules
- Semua plot di `assets/plots/` harus berasal dari eksekusi nyata notebook.
- Dilarang membuat grafik palsu, contoh prediksi fiktif, atau screenshot *mockup* sebagai bukti.
- Gunakan *relative path* pada seluruh tautan gambar Markdown agar dirender langsung oleh GitHub.

## 19. Definition of Done (DoD)
Sebuah perubahan dianggap selesai hanya jika:
1. Kode/dokumen mengikuti struktur tetap tanpa file yatim/duplikat.
2. Seluruh tes yang relevan lulus (`pytest -v` dan/atau `npm run build`).
3. Seluruh tautan relatif Markdown valid dan angka cocok dengan `reports/`.
4. Status fitur yang belum diuji dinyatakan secara eksplisit.

## 20. Git Hygiene & Commit Conventions
- Gunakan format *Conventional Commits*: `feat(day81): ...`, `fix(backend): ...`, `docs(day81): ...`, `refactor(day81): ...`, `test(backend): ...`.
- Pastikan tidak ada `.venv/`, `node_modules/`, `models/*.pt`, atau file `.zip` besar yang masuk staging (`git status --short`).

## 21. Prohibited Actions
- Memalsukan hasil training/evaluasi atau memodifikasi file JSON/CSV di `reports/` secara manual.
- Menghapus/mengganti nama direktori standar root.
- Menjalankan training ulang tanpa permintaan eksplisit ketika `models/signlite_bisindo.onnx` sudah terverifikasi.
- Mengklaim pengujian telah dijalankan padahal tidak dijalankan.

## 22. Pre-Commit Change Checklist
- [ ] `git status --short` bersih dari `.venv/`, `node_modules/`, `*.pt`, `*.zip`.
- [ ] `python -m pytest -v` lulus (jika menyentuh `backend/`).
- [ ] `npm run build` di `frontend/` lulus (jika menyentuh `frontend/`).
- [ ] Semua angka metrik konsisten dengan `reports/*.json` & `reports/*.csv`.
- [ ] Tautan relatif & gambar di `README.md`, `docs/id/`, `docs/en/` valid.
