# Limitations, Risks & Claim Boundaries — SignLite BISINDO

## 1. Research & Data Limitations
1. **Cross-Split Near-Duplicates (Confirmed):** `dataset_81_1` ships with `flip*`, `rotate*`, and `augmented_image*` files. Across 5 simulated splits, 62.3–64.0% of test images have a near-identical partner in train (correlation > 0.98), and a model-free nearest neighbour on 32x32 thumbnails reaches 91.1–92.5%. The 99.87% score is therefore very likely optimistic. Source: `reports/near_duplicate_audit.json`.
2. **Generalization Not Measured:** Sources carry no `signer_id`/`session_id` and there is no external test. Webcam output was observed to be less stable but has not been measured.
3. **Static Fingerspelling Only:** Supports static `A–Z` BISINDO alphabet gestures only; does not recognize dynamic word-level signing or one-hand SIBI signs.
4. **No Automatic Hand Localization:** Relies on a fixed centered ROI guide (`76%`).
5. **Chirality Claim Withdrawn:** The pipeline applies no horizontal flip, but 99.64% of the bundled `flip*` files mirror another file. In a small check, 8 of 8 mirrored samples kept their original predicted label.

## 2. Application & Testing Gaps
- `POST /api/predict/frame`, `POST /api/predict/video`, and `WS /ws/live` were exercised manually through `TestClient` but **have no automated tests**. Video has only been tested with a synthetic clip, not real BISINDO footage.
- A held letter locks again after every cooldown: a clip holding A, D, and G for 3 seconds each yields `AADDDGGG`.
- Video analysis stops silently after 150 sampled frames (about 50 seconds at 3 fps).
- Image mode always returns a letter even at low confidence; the webcam HTTP fallback applies no smoothing.
- The backend does not load `.env` by itself, so CORS defaults to `*`. There is no authentication or upload size limit.
- Local Web Speech TTS voice quality depends on OS/browser language packs installed on the user's machine.
- Docker packaging and CI/CD workflows are planned but not yet implemented.

## 3. Explicit Claim Boundaries
| Dimension | Verified (Claimed) | Unverified (Not Claimed) |
| :--- | :--- | :--- |
| **Leakage** | 0 exact MD5 cross-split overlap | "Zero leakage", 0 near-duplicates, or cross-signer disjointness |
| **Accuracy** | 99.87% in-domain Macro-F1 on the notebook split (`n = 1,591`), always with the near-duplicate caveat | 99.87% as webcam or real-world accuracy |
| **Runtime** | ONNX CPU parity `8.34e-06`, `1.59 ms` Kaggle / `2.034 ms` local warm-up | Calibrated probability reliability on out-of-distribution inputs |
| **Maturity** | Working local research prototype & full-stack studio | Certified assistive or production-grade communication system |

## 4. Prioritized Improvement Roadmap
1. **P1 — Group Split & Retrain:** Keep every derivative of one photo in the same split and report the new score.
2. **P2 — External Evaluation:** Record new signers and rooms.
3. **P3 — Automated Tests:** `/ws/live`, `/api/predict/frame`, `/api/predict/video`, and the UI.
4. **P4 — Hand Detector, Calibration & `no-hand` Class:** Stop forcing a letter on every webcam frame.
