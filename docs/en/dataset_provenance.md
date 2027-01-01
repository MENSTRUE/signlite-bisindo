# Dataset Card & Provenance — SignLite BISINDO

## 1. Dataset Overview
This project audits **4 public Kaggle datasets** (2 two-hand **BISINDO** datasets used for primary training/evaluation and 2 one-hand **SIBI** datasets audited separately and strictly excluded from training). All four sources were curated into Kaggle input `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo`.

## 2. Verified Upstream Dataset Sources
| Folder | Role | Dataset Name | Upstream URL | Sign System | License | Version / Access Date |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `dataset_81_1` | **Primary Train/Val/Test** | Indonesian Sign Language (BISINDO) — Agung Ma'ruf | https://www.kaggle.com/datasets/agungmrf/indonesian-sign-language-bisindo | BISINDO (2-hand) | *Unverified* (check Kaggle page) | *Not recorded in log* |
| `dataset_81_2` | **Primary Train/Val/Test** | Abjad Bahasa Isyarat Indonesia (BISINDO) — Meisya Vira | https://www.kaggle.com/datasets/meisyavira/abjad-bahasa-isyarat-indonesia-bisindo | BISINDO (2-hand) | *Unverified* (check Kaggle page) | *Not recorded in log* |
| `dataset_81_3` | **Secondary Audited Only** | LEMLITBANG SIBI Alphabets | https://www.kaggle.com/datasets/mlanangafkaar/datasets-lemlitbang-sibi-alphabets | SIBI (1-hand, excluded) | **CC BY 4.0** | *Not recorded in log* |
| `dataset_81_4` | **Secondary Audited Only** | Combined SIBI Dataset | https://www.kaggle.com/datasets/alfarizy29/combined-sibi-dataset | SIBI (1-hand, excluded) | *Unverified* (check Kaggle page) | *Not recorded in log* |

## 3. Semantic Separation Rationale (BISINDO vs SIBI)
Although both systems encode the `A–Z` alphabet, **BISINDO** is Indonesia's natural two-hand sign language, whereas **SIBI** is a standardized one-hand system derived from ASL. Merging both into shared letter labels introduces conflicting visual gestures for the same class. Therefore, `dataset_81_3` and `dataset_81_4` are logged solely in `reports/auxiliary_sources_audit.json` and excluded from all training, validation, and testing splits.

## 4. Audit & Deduplication Summary
Source: `reports/auxiliary_sources_audit.json` and `reports/leakage_audit.json`.

| Source / Stage | Total Image Files | A–Z Labeled | Classes Found | Usage Status |
| :--- | :---: | :---: | :---: | :--- |
| `dataset_81_1` (BISINDO) | 11,470 | 11,470 | 26 | Primary Pool |
| `dataset_81_2` (BISINDO) | 650 | 650 | 26 | Primary Pool |
| `dataset_81_3` (SIBI) | 1,884 | 1,832 | 26 | Excluded (Audit Only) |
| `dataset_81_4` (SIBI) | 2,363 | 2,363 | 26 | Excluded (Audit Only) |
| **Raw Primary Total** | **12,120** | **12,120** | **26** | PIL-verified (`0` corrupt) |
| **Exact MD5 Duplicates Removed** | **-1,514** | **-1,514** | — | Removed prior to split |
| **Final Unique Primary Total** | **10,606** | **10,606** | **26** | Split `7,424 / 1,591 / 1,591` (`0` overlap) |

![Dataset Overview](../../assets/plots/01_dataset_overview.png)

## 5. Storage Locations & Re-Acquisition Guide
- **Git Repository:** Stores no raw datasets (no `datasets/` directory). Only 8 resized held-out test samples (`320x320`) live in `models/sample_images/` for 1-click UI verification.
- **Local Workstation Archive:** `D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip` (`27,922` files, `4,186,295,377` bytes, SHA-256 `57dc2aba2278f86c82a077f24389ac7c9a524cc021a5df32f58fd4dd09507bab`, verified 2 Jan 2027).
- **Second Backup:** *Unverified.* Whether Kaggle `loliwibu/day-81-dataset` is public or private was not checked either.
- **Kaggle Input Dataset:** `/kaggle/input/datasets/loliwibu/day-81-dataset/day81_signlite_bisindo`.
- **Re-Acquisition Steps:**
  1. Download all four datasets from the upstream Kaggle URLs listed in Section 2.
  2. Extract them into `day81_signlite_bisindo/dataset_81_1` through `dataset_81_4`.
  3. Upload or attach as Kaggle Notebook input and run `notebooks/day81_signlite_bisindo.ipynb`.

## 6. Dataset Limitations & Unverified Items
- **Missing Signer/Session Metadata:** Upstream BISINDO datasets lack `signer_id` and recording session identifiers, preventing signer-grouped splitting.
- **Bundled Augmentation:** See Section 7.
- **Unverified Items:** Kaggle version, download date, and license of `dataset_81_1`, `dataset_81_2`, `dataset_81_4`. The copies of the Kaggle pages readable during the audit state no license or version. **Needed:** open each page while signed in, record *License* and version, and fill in [`../registri/REGISTRI_DATASET.csv`](../registri/REGISTRI_DATASET.csv). Until then, do not redistribute images.

## 7. Composition & Near-Duplicates
Source: `reports/near_duplicate_audit.json`.

| Filename prefix (unique images) | Count | Meaning |
| :--- | :---: | :--- |
| `rotate*` | 3,822 | Rotated versions |
| `flip*` | 3,061 | 99.64% confirmed mirrors of another file |
| `augmented_image*` | 1,702 | Augmented, judging by filename |
| Other | 2,021 | Includes the 650 `dataset_81_2` images |

- 285 of 650 `dataset_81_2` images have a partner in `dataset_81_1` (> 0.99), so the two sources are **not independent**.
- At the 0.98 threshold, 10,606 images form 4,751 visual groups. Rotations are not searched, so the number of truly distinct photos is likely lower.
- `dataset_81_1` also ships YOLO-format bounding boxes (`labels/*.txt`), unused here and a possible basis for a hand detector.

```powershell
pip install scikit-learn
python scripts\audit_near_duplicates.py "D:\porto\100 day\datasets_cv\packed_zips\day81_signlite_bisindo.zip"
```
