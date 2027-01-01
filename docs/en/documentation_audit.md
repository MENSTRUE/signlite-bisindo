# Documentation Audit & Quality Gate — SignLite BISINDO

- **Date:** 2 January 2027 · **Audited commit:** `ed50cf9bf3e9738606f93ca953a2bcf4d82244d6` (`main`)
- **Standard:** [MENSTRUE/documentation](https://github.com/MENSTRUE/documentation)
- **Test environment:** clean Linux clone (Python 3.13.18, Node 22.24.0), plus the project folder and dataset archive on the owner's computer (read-only)
- **Application code changes:** none. The only new non-document files are `scripts/audit_near_duplicates.py` and its output, `reports/near_duplicate_audit.json`.

## 1. Conclusion
Inference **can be recovered** from GitHub without retraining. The 99.87% score **must not be read as real-world accuracy** because the split contains near-duplicates. Retraining and a second backup are **unverified**.

## 2. Claim-Evidence Matrix
| Claim | Evidence | Status | Risk |
| :--- | :--- | :--- | :--- |
| 99.87% Macro-F1, `n = 1,591` | `reports/test_metrics.json`, notebook Cell 8 | Verified from artifacts; not recomputed | High: affected by near-duplicates |
| 0 MD5 overlap; 1,514 duplicates; 10,606 unique | `reports/leakage_audit.json`; recomputed from the archive | Verified | Low |
| Split is free of visual leakage | `reports/near_duplicate_audit.json` | **Refuted** | High |
| Training data is chirality-safe | 99.64% of `flip*` files mirror another file | **Refuted** | Medium |
| Champion selected on validation | Notebook Cell 6, `reports/validation_selection.json` | Verified | Medium: validation is affected too |
| ONNX parity `8.34e-06` | `reports/onnx_validation.json` | Verified from artifacts | Low |
| 1.59 ms latency | `reports/onnx_validation.json` | Kaggle CPU only, inference only | Medium: one laptop request took 72.75 ms |
| REST API, video, and WebSocket work | `TestClient` checks, 2 Jan 2027 | Verified; partly outside `pytest` | Medium |
| `.env` controls CORS | `backend/app/core/config.py:20-25` | **Refuted** without `--env-file` | Medium |
| Webcam accuracy | No test data | Missing | High |
| Primary dataset licenses | Not recorded | Unverified | High for redistribution |

## 3. Quality Gate
| Check | Status | Evidence |
| :--- | :--- | :--- |
| Repo, branch, commit identified | PASS | `main` @ `ed50cf9` |
| README matches implementation | PASS | Incorrect claims corrected in this audit |
| All installation commands tried | UNKNOWN | Install, tests, and build pass on Linux; PowerShell equivalents on clean Windows and the backup commands were not tried |
| API, UI, or app has a smoke test | PASS | `pytest` 2 passed; build 0 errors; UI has no automated tests |
| Dataset provenance, version, license recorded | FAIL | URLs present; versions, access dates, and three licenses unknown |
| Dataset available locally and in a second backup | UNKNOWN | Local PASS; second backup not evidenced |
| Cleaning, leakage, and split documented | PASS | Including the split weakness |
| Checkpoint found or URL verified | PASS | ONNX in Git; `.pt` local |
| SHA-256, class mapping, preprocessing correct | PASS | 33/33 artifacts match |
| Inference from recovered checkpoint works | PASS | Clean clone: 8/8 samples correct |
| Validation, held-out, external kept separate | PASS | External evaluation declared missing |
| Risks and domain shift documented | PASS | [`limitations.md`](limitations.md) |
| No secrets / private data leaked | PASS | None found in tracked files; older Git history not scanned |
| Internal links and visuals valid | PASS | Checked by script; not every external link was tested |
| Git diff reviewed before publishing | UNKNOWN | Owner task before commit |

**Release status:** *Recoverable* for inference: **yes**. *Reproducible* for training: **not proven**. *Documentation ready*: **not yet**, until dataset licenses and versions are recorded.

## 4. Code Findings (Not Changed)
1. `backend/app/core/config.py` does not load `.env`; CORS defaults to `*` with `allow_credentials=True`.
2. `smoother.py` stores `last_emitted_label` but never uses it to prevent repeated letters.
3. `WebcamStudioPage.tsx`: if the WebSocket drops while a frame awaits its reply, `inFlightRef` appears to stay `true`, stalling the HTTP fallback. This comes from reading the code and has **not been reproduced**.
4. Image and video uploads are read fully into memory with no size limit.
5. The app's footer and "zero-leakage" label still carry the old claims.

## 5. Unverified Items and What Is Needed
| Item | Needed |
| :--- | :--- |
| Dataset licenses, versions, download dates | Open the Kaggle pages while signed in and fill in the registry |
| Second backup | Copy both ZIPs to another device and match the hashes |
| Leak-free score | Group split and retraining |
| Webcam/video accuracy | Labelled recordings from new signers and rooms |
| Loading the `.pt` checkpoints | Run in a PyTorch 2.11 environment |
| Install on a new Windows machine | Run Scenario A in [`reproducibility.md`](reproducibility.md) |
