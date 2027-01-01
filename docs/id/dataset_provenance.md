# Dataset Card & Provenance — SignLite BISINDO

## 1. Identitas & Ringkasan Dataset
Proyek ini mengaudit **4 sumber dataset publik Kaggle** (2 dataset **BISINDO** 2-tangan sebagai data utama dan 2 dataset **SIBI** 1-tangan sebagai audit sekunder yang dikecualikan dari pelatihan). Seluruh sumber dikurasi ke dalam paket input Kaggle `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo`.

## 2. Daftar Sumber Hulu Asli
| Folder | Peran | Nama Dataset | Tautan Hulu Asli | Sistem Isyarat | Lisensi | Versi / Tanggal Akses |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `dataset_81_1` | **Primary Train/Val/Test** | Indonesian Sign Language (BISINDO) — Agung Ma'ruf | https://www.kaggle.com/datasets/agungmrf/indonesian-sign-language-bisindo | BISINDO (2-tangan) | *Belum terverifikasi* (cek halaman Kaggle) | *Belum terverifikasi di log* |
| `dataset_81_2` | **Primary Train/Val/Test** | Abjad Bahasa Isyarat Indonesia (BISINDO) — Meisya Vira | https://www.kaggle.com/datasets/meisyavira/abjad-bahasa-isyarat-indonesia-bisindo | BISINDO (2-tangan) | *Belum terverifikasi* (cek halaman Kaggle) | *Belum terverifikasi di log* |
| `dataset_81_3` | **Secondary Audited Only** | LEMLITBANG SIBI Alphabets | https://www.kaggle.com/datasets/mlanangafkaar/datasets-lemlitbang-sibi-alphabets | SIBI (1-tangan, dikecualikan) | **CC BY 4.0** | *Belum terverifikasi di log* |
| `dataset_81_4` | **Secondary Audited Only** | Combined SIBI Dataset | https://www.kaggle.com/datasets/alfarizy29/combined-sibi-dataset | SIBI (1-tangan, dikecualikan) | *Belum terverifikasi* (cek halaman Kaggle) | *Belum terverifikasi di log* |

## 3. Rasional Pemisahan Semantik (BISINDO vs SIBI)
Meskipun sama-sama memetakan huruf `A–Z`, **BISINDO** merupakan bahasa isyarat alami komunitas Tuli Indonesia yang mayoritas menggunakan **dua tangan**, sedangkan **SIBI** menggunakan **satu tangan** (berakar dari ASL). Menggabungkan keduanya ke label huruf yang sama menciptakan konflik semantik visual dan menurunkan konsistensi prediksi. Oleh karena itu, `dataset_81_3` dan `dataset_81_4` hanya diaudit ke `reports/auxiliary_sources_audit.json` dan **tidak dimasukkan ke training, validasi, maupun test**.

## 4. Statistik Audit & Deduplikasi
Sumber: `reports/auxiliary_sources_audit.json` dan `reports/leakage_audit.json`.

| Sumber / Tahap | Jumlah File Gambar | Berlabel A–Z | Kelas Terdeteksi | Status Penggunaan |
| :--- | :---: | :---: | :---: | :--- |
| `dataset_81_1` (BISINDO) | 11,470 | 11,470 | 26 | Masuk Primer |
| `dataset_81_2` (BISINDO) | 650 | 650 | 26 | Masuk Primer |
| `dataset_81_3` (SIBI) | 1,884 | 1,832 | 26 | Dikecualikan (Audit Saja) |
| `dataset_81_4` (SIBI) | 2,363 | 2,363 | 26 | Dikecualikan (Audit Saja) |
| **Total Primer Mentah** | **12,120** | **12,120** | **26** | Diverifikasi PIL (`0` korup) |
| **Duplikat MD5 Eksak Dihapus** | **-1,514** | **-1,514** | — | Dihapus sebelum split |
| **Total Primer Unik Akhir** | **10,606** | **10,606** | **26** | Split `7,424 / 1,591 / 1,591` (`0` overlap) |

![Dataset Overview](../../assets/plots/01_dataset_overview.png)

## 5. Lokasi Penyimpanan & Cara Memperoleh Kembali
- **Repository Git:** Tidak menyimpan raw dataset (mematuhi aturan anti-`datasets/`). Hanya menyimpan 8 sampel *held-out* (`320x320`) di `models/sample_images/` untuk demo UI.
- **Arsip Lokal Workstation:** `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` (`27.922` file, `4.186.295.377` byte, SHA-256 `57dc2aba2278f86c82a077f24389ac7c9a524cc021a5df32f58fd4dd09507bab`, diverifikasi 2 Jan 2027).
- **Backup Kedua:** *Belum terverifikasi.* Status publik/privat Kaggle `loliwibu/day-81-dataset` juga belum diperiksa.
- **Kaggle Dataset Input:** `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo`.
- **Cara Re-Akuisisi Jika Arsip Lokal Hilang:**
  1. Unduh keempat dataset dari URL Kaggle pada Bagian 2 (melalui browser atau `kaggle datasets download -d <slug>`).
  2. Ekstrak masing-masing ke folder `day81_signlite_bisindo/dataset_81_1` hingga `dataset_81_4`.
  3. Unggah sebagai Kaggle Dataset (atau pasang langsung ke Notebook) lalu jalankan `notebooks/day81_signlite_bisindo.ipynb`.

## 6. Keterbatasan Dataset & Informasi Belum Terverifikasi
- **Tidak Ada Metadata Signer/Session:** Kedua sumber primer BISINDO tidak menyediakan ID pembicara (*signer_id*) maupun ID sesi perekaman, sehingga tidak memungkinkan *group split* berbasis individu.
- **Augmentasi Bawaan:** Lihat Bagian 7.
- **Item Belum Terverifikasi:** Versi Kaggle, tanggal unduh, dan lisensi `dataset_81_1`, `dataset_81_2`, `dataset_81_4`. Salinan halaman Kaggle yang dapat dibaca saat audit tidak mencantumkan lisensi atau versi. **Yang diperlukan:** buka tiap halaman saat login, catat kolom *License* dan versi, lalu isi [`../registri/REGISTRI_DATASET.csv`](../registri/REGISTRI_DATASET.csv). Sampai itu selesai, jangan redistribusikan gambar.

## 7. Komposisi & Near-Duplicate
Sumber: `reports/near_duplicate_audit.json`.

| Awalan nama file (gambar unik) | Jumlah | Arti |
| :--- | :---: | :--- |
| `rotate*` | 3.822 | Versi diputar |
| `flip*` | 3.061 | 99,64% terbukti cermin file lain |
| `augmented_image*` | 1.702 | Augmentasi menurut nama file |
| Lainnya | 2.021 | Termasuk 650 gambar `dataset_81_2` |

- 285 dari 650 gambar `dataset_81_2` punya kembaran di `dataset_81_1` (> 0,99), jadi kedua sumber **tidak independen**.
- Pada ambang 0,98, 10.606 gambar membentuk 4.751 kelompok visual. Rotasi tidak dicari, sehingga jumlah foto yang benar-benar berbeda kemungkinan lebih sedikit.
- `dataset_81_1` juga memuat label *bounding box* format YOLO (`labels/*.txt`) yang tidak dipakai proyek ini, dan dapat menjadi bahan detektor tangan.

```powershell
pip install scikit-learn
python scripts\audit_near_duplicates.py "D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip"
```
