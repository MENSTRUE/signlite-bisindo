# Complete Technical Documentation — English (`docs/en/`)

Welcome to the English documentation hub for **SignLite BISINDO (Day 81 / 100)**. Every metric, file path, and implementation status documented here is strictly audited against the live repository [`MENSTRUE/signlite-bisindo`](https://github.com/MENSTRUE/signlite-bisindo.git).

## Document Index
1. [Dataset Provenance & Dataset Card](dataset_provenance.md) — Verified upstream Kaggle URLs, BISINDO vs SIBI semantic separation, licenses, storage, and re-acquisition instructions.
2. [Methodology](methodology.md) — End-to-end research workflow, preprocessing, augmentation, model architectures, and deterministic temporal smoothing policy.
3. [Experiments](experiments.md) — Baselines, 5-model validation comparison, per-epoch learning dynamics, and champion selection rationale.
4. [Model Card](model_card.md) — Intended use, ONNX I/O contracts, performance, numerical parity, bias, safety boundaries, and standalone inference without retraining.
5. [Evaluation](evaluation.md) — Stratified 70/15/15 split, validation lock, single held-out test metrics, 95% CI, evaluation plots, and error analysis.
6. [Limitations](limitations.md) — Known technical limits, live webcam domain shift, confirmed near-duplicates, explicit claim boundaries, and improvement priorities.
7. [Architecture](architecture.md) — System diagram, modular backend/frontend layout, REST & WebSocket contracts, and data flow.
8. [Reproducibility, Backup & Disaster Recovery](reproducibility.md) — Environment, determinism, Kaggle rerun steps, SHA-256 checksum verification, backup strategy, and disaster recovery runbook.
9. [Deployment](deployment.md) — Local vs production configuration, environment variables, HTTPS camera requirements, security, and readiness checklist.
10. [Troubleshooting](troubleshooting.md) — Common issues, root causes, PowerShell inspection commands, verified fixes, and validation steps.
11. [Documentation Audit & Quality Gate](documentation_audit.md) — Claim-evidence matrix, PASS/FAIL/UNKNOWN status, and unverified items.

> Bahasa Indonesia primary documentation with matching coverage is available at [`../id/README.md`](../id/README.md).
