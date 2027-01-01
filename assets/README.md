# Assets — Inventaris Visual & Diagram (`assets/`)

Direktori ini mengelola seluruh aset visual proyek dengan aturan bukti nyata (dilarang menaruh grafik atau tangkapan layar fiktif).

## Inventaris Aktual
| Subdirektori | Isi Aktual | Asal & Keterangan |
| :--- | :--- | :--- |
| `plots/` | `01_dataset_overview.png`<br>`02_learning_curves.png`<br>`03_test_evaluation.png` | Dihasilkan langsung oleh eksekusi nyata `notebooks/day81_signlite_bisindo.ipynb` dan dirender otomatis di [`../README.md`](../README.md) serta tab Audit UI (`/plots/...`). |
| `diagrams/` | `inference_pipeline.mmd` | Diagram alur inferensi Mermaid dari input hingga TTS lokal. |
| `examples/` | `.gitkeep` *(belum ada aset gambar)* | Disediakan untuk contoh visualisasi *ground truth vs prediction* nyata bila diekspor di iterasi berikutnya. |
| `screenshots/` | `Screenshot 2027-01-01 185303.png` | Aplikasi lokal yang berjalan, tab *Image & Held-Out Samples*; ditampilkan di [`../README.md`](../README.md). Nama file mengandung spasi, jadi tulis `%20` pada tautan Markdown. |

## Konvensi Penggunaan di Markdown
- Selalu panggil gambar memakai *relative path* (contoh: `assets/plots/03_test_evaluation.png` dari root, atau `../../assets/plots/03_test_evaluation.png` dari `docs/id/`).
- Sertakan *alt text* deskriptif dan interpretasi singkat di bawah setiap gambar.
