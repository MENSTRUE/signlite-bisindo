# Laporan Eksperimen & Perbandingan Model — SignLite BISINDO

Seluruh eksperimen dijalankan dengan `SEED = 42` pada split validasi identik (`n = 1,591`, 26 kelas BISINDO unik).

## 1. Matriks Konfigurasi Eksperimen
| Model | Keluarga | Pretrained | Epoch | Learning Rate | Catatan Arsitektur / Fitur |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `baseline_majority` | Trivial | Tidak | — | — | Selalu memprediksi kelas mayoritas dari train set |
| `rgb_patch_logreg` | Classical CV | Tidak | max_iter=300 | — | 16x16 RGB + histogram warna 3x16 bin + StandardScaler + LogReg (`C=0.5`, sampel 4.000 train) |
| `custom_light_cnn` | Custom CNN | Tidak | 12 | `1.5e-3` | 4 blok Conv-BN-SiLU (`32->64->128->256`) + AdaptiveAvgPool + Dropout `0.30` |
| `mobilenet_v3_small` | Transfer Learning | Ya (ImageNet) | 12 | `8e-4` | Linear head akhir `-> 26` kelas |
| `resnet18_transfer` | Transfer Learning | Ya (ImageNet) | 10 | `4e-4` | `Dropout(0.25) -> Linear -> 26` kelas |

## 2. Hasil Perbandingan pada Validation Split (`n = 1,591`)
Sumber: `reports/validation_comparison.csv`

| Peringkat | Model | Val Macro-F1 | Val Accuracy | Val Balanced Acc |
| :---: | :--- | :---: | :---: | :---: |
| 1 | **`mobilenet_v3_small` (Champion)** | **99,94%** (`0.999363`) | **99,94%** (`0.999371`) | **99,93%** (`0.999337`) |
| 2 | `resnet18_transfer` | 99,62% (`0.996247`) | 99,62% (`0.996229`) | 99,63% (`0.996276`) |
| 3 | `rgb_patch_logreg` | 74,91% (`0.749075`) | 74,92% (`0.749214`) | 74,87% (`0.748707`) |
| 4 | `custom_light_cnn` | 67,04% (`0.670375`) | 66,81% (`0.668133`) | 66,72% (`0.667246`) |
| 5 | `baseline_majority` | 0,33% (`0.003286`) | 4,46% (`0.044626`) | 3,85% (`0.038462`) |

## 3. Dinamika Pelatihan (Training History Terverifikasi)
- **`mobilenet_v3_small`:** Mulai epoch 1 sudah mencapai `val_f1 = 0.9534` (`loss = 0.9274`), menembus `0.9962` di epoch 3, `0.9987` di epoch 8, dan stabil pada puncak **`0.9994`** di epoch 10–12 (`loss = 0.3589`).
- **`resnet18_transfer`:** Epoch 1 `val_f1 = 0.9683`, memuncak pada **`0.9962`** di epoch 6–7, lalu sedikit turun ke `0.9949` di epoch 8–10 (checkpoint terbaik epoch 6/7 dikunci otomatis).
- **`custom_light_cnn`:** Belajar jauh lebih lambat dari nol — epoch 1 `val_f1 = 0.1318`, naik bertahap hingga **`0.6704`** di epoch 12 (`loss = 1.8994`), menunjukkan fitur pretrained sangat krusial pada skala ~7,4 ribu gambar.

![Learning Curves & Validation Comparison](../../assets/plots/02_learning_curves.png)

## 4. Alasan Pemilihan Champion
1. **Skor Validasi Tertinggi:** `mobilenet_v3_small` unggul atas `resnet18_transfer` (+0,31% Macro-F1).
2. **Efisiensi Edge/CPU:** Ukuran file ONNX hanya `5,9 MB` (~7x lebih kecil dibanding `resnet18`) dengan latensi median `1,59 ms` pada CPU, sangat ideal untuk streaming WebSocket *real-time*.
3. **Temuan Penting dari Baseline Klasik:** Skor `rgb_patch_logreg` (`74,91%`) pada resolusi 16x16 adalah tanda awal kemiripan antar gambar. Audit lanjutan membuktikannya: *nearest neighbour* 32x32 tanpa model mencapai 91,1–92,5% pada split simulasi (`reports/near_duplicate_audit.json`). Selisih antar model di atas 99% karena itu tidak bermakna banyak; peringkat champion perlu diuji ulang dengan *group split*.
