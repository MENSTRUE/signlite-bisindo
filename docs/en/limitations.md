# Limitations, Risks & Claim Boundaries — SignLite BISINDO

## 1. Research & Data Limitations
1. **Live Webcam Domain Shift (Observed):** Training photos are tight close-ups of hands over plain backgrounds. Full-frame laptop webcams in cluttered rooms with uneven lighting exhibit noticeably lower stability than held-out test samples.
2. **Near-Duplicate & Session Leakage Risk:** Exact MD5 deduplication eliminates byte-identical copies (`0` overlap), but consecutive video frames shifted by a few pixels from the same recording session may span splits because upstream sources provide no `signer_id`.
3. **Static Fingerspelling Only:** Supports static `A–Z` BISINDO alphabet gestures only; does not recognize dynamic word-level signing or one-hand SIBI signs.
4. **No Automatic Hand Localization:** Relies on a fixed centered square ROI guide (`76%`) rather than a dedicated hand detector.

## 2. Application & Testing Gaps
- `POST /api/predict/video` and `WS /ws/live` are implemented but **lack automated pytest coverage**, and the video decoder has not yet been benchmarked on a real `.mp4` BISINDO signing clip.
- Local Web Speech TTS voice quality depends on OS/browser language packs installed on the user's machine.
- Docker packaging and CI/CD workflows are planned but not yet implemented.

## 3. Explicit Claim Boundaries
| Dimension | Verified (Claimed) | Unverified (Not Claimed) |
| :--- | :--- | :--- |
| **Leakage** | 0 exact MD5 cross-split overlap | 0 visual near-duplicates or cross-signer disjointness |
| **Accuracy** | 99.87% Macro-F1 & 100% Top-3 on 1,591 held-out images | 99.87% accuracy on unseen rooms/webcams |
| **Runtime** | ONNX CPU parity `8.34e-06`, `1.59 ms` Kaggle / `2.034 ms` local warm-up | Calibrated probability reliability on out-of-distribution inputs |
| **Maturity** | Working local research prototype & full-stack studio | Certified assistive or production-grade communication system |

## 4. Prioritized Improvement Roadmap
1. **P1 — Hand ROI Detector:** Insert MediaPipe Hands or a lightweight YOLO hand cropper before `mobilenet_v3_small` to eliminate background clutter.
2. **P2 — Signer-Disjoint External Benchmark:** Capture unseen multi-room evaluation clips grouped strictly by `signer_id`.
3. **P3 — Full Automated Test Coverage:** Add pytest cases for `/ws/live` and `/api/predict/video` plus frontend component tests.
4. **P4 — Calibration & OOD Class:** Add temperature scaling and an explicit `no-hand / background` class.
