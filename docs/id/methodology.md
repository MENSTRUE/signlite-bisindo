# Metodologi Penelitian & Engineering — SignLite BISINDO

## 1. Alur Penelitian End-to-End
1. **Audit & Seleksi Sumber:** Memvalidasi struktur direktori dan memisahkan sistem isyarat BISINDO (2-tangan) dari SIBI (1-tangan).
2. **Integritas & Deduplikasi MD5:** Memverifikasi tiap citra dengan `PIL.Image.verify()` dan menghapus duplikat byte-level. Langkah ini tidak menangkap versi flip/rotate; lihat [`limitations.md`](limitations.md).
3. **Stratified Split 70/15/15:** Menjaga proporsi seluruh 26 kelas A–Z pada `train` (`7,424`), `val` (`1,591`), dan `test` (`1,591`) dengan `SEED = 42` dan `assert cross_split_md5_overlap == 0`.
4. **Komparasi Multi-Keluarga Model:** Mengevaluasi baseline mayoritas, *classical CV*, CNN dari nol, dan 2 arsitektur *transfer learning* pada split validasi.
5. **Penguncian Champion & Evaluasi 1 Kali:** Memilih champion berdasarkan *Validation Macro-F1* lalu melakukan 1 kali evaluasi final pada *Held-Out Test* lengkap dengan 95% Bootstrap CI.
6. **Ekspor & Validasi ONNX CPU:** Mengekspor ke Opset 17, memverifikasi paritas numerik terhadap PyTorch (`< 1e-4`), dan membakukan kebijakan *temporal smoothing* secara terpisah di `models/gesture_policy.json`.

## 2. Preprocessing & Augmentasi
- **Normalisasi Orientasi:** `ImageOps.exif_transpose(im).convert("RGB")` mencegah gambar berotasi salah akibat tag EXIF kamera ponsel.
- **Ukuran & Normalisasi:** Resize ke `224x224` dan normalisasi ImageNet (`mean = [0.485, 0.456, 0.406]`, `std = [0.229, 0.224, 0.225]`).
- **Augmentasi Training:**
  - `RandomResizedCrop(224, scale=(0.78, 1.0), ratio=(0.85, 1.15))`
  - `RandomRotation(degrees=12)`
  - `ColorJitter(brightness=0.25, contrast=0.25, saturation=0.20, hue=0.04)`
- **Tanpa `RandomHorizontalFlip`, tetapi Data Sumber Sudah Tercermin:** Notebook menonaktifkan flip karena posisi tangan dominan dianggap penting. Audit 2 Januari 2027 menemukan `dataset_81_1` sudah berisi 3.061 file `flip*` unik dan 99,64%-nya cermin file lain. Jadi asumsi itu **tidak benar-benar diterapkan** pada data latih. Inferensi webcam tetap tidak mencerminkan input (`mirror_model_input: false`).

## 3. Arsitektur Model & Fungsi Loss
- **Class-Weighted Cross-Entropy:** Menggunakan bobot invers frekuensi kelas (`N / (26 * count_c)`) ditambah `label_smoothing = 0.05` untuk mengurangi *overconfidence* dan menjaga keseimbangan antar huruf.
- **Arsitektur Champion (`mobilenet_v3_small`):** Backbone ringan dengan *depthwise separable convolutions*, modul *Squeeze-and-Excitation* (SE), dan aktivasi `Hardswish` yang sangat optimal untuk latensi CPU (~`1,59 ms`), dengan *classifier head* terakhir diubah menjadi 26 logit output.
- **Optimizer & Penjadwalan:** `AdamW` (`weight_decay = 1e-4`), `CosineAnnealingLR`, batch size `64`, dan *Automatic Mixed Precision* (AMP) pada Tesla T4.

## 4. Pemisahan ML dan Kebijakan Deterministik
Bobot ML (`signlite_bisindo.onnx`) hanya menghasilkan logit 26 kelas untuk 1 frame tunggal. Seluruh logika stabilisasi sekuensial dipisahkan secara deterministik di `models/gesture_policy.json` dan `backend/app/inference/smoother.py`:
- **Sliding Window:** `7` frame terakhir.
- **Confidence Floor:** Frame dengan probabilitas `< 0.65` tidak diberi suara (dan mengurangi jendela lama).
- **Kunci Huruf:** Membutuhkan minimal `4` suara konsisten serta jeda `cooldown = 1200 ms` sebelum menambahkan huruf ke transkrip dan memicu TTS lokal.
