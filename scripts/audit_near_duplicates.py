"""Audit near-duplicate / augmentasi bawaan pada dua sumber primer BISINDO (hanya membaca).

Pemakaian (dari root repo):
    python scripts/audit_near_duplicates.py "D:/.../day81_signlite_bisindo.zip" --out reports/near_duplicate_audit.json

Dependensi tambahan di luar backend/requirements.txt: scikit-learn
Split asli notebook TIDAK tersimpan per file, jadi skrip mensimulasikan prosedur split yang sama
(70/15/15, stratified, random_state=42) pada beberapa urutan file.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from sklearn.model_selection import train_test_split

EXTS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
THRESHOLDS = (0.95, 0.98, 0.99)
_ZIP: zipfile.ZipFile | None = None
_PATH = ""


def _init(path: str) -> None:
    global _PATH
    _PATH = path


def _load(name: str):
    global _ZIP
    if _ZIP is None:
        _ZIP = zipfile.ZipFile(_PATH)
    raw = _ZIP.read(name)
    im = Image.open(io.BytesIO(raw))
    im.draft("RGB", (64, 64))
    thumb = ImageOps.exif_transpose(im).convert("RGB").resize((32, 32), Image.Resampling.BILINEAR)
    return name, hashlib.md5(raw).hexdigest(), np.asarray(thumb, np.uint8)


def source(n: str) -> str:
    return re.search(r"dataset_81_\d", n)[0]


def label(n: str) -> str:
    return n.split("/")[-2].upper()


def prefix(n: str) -> str:
    m = re.match(r"(flip|rotate|augmented_image)", n.split("/")[-1])
    return m[1] if m else "lainnya"


def unit(a: np.ndarray) -> np.ndarray:
    a = a.reshape(len(a), -1).astype(np.float32)
    a -= a.mean(1, keepdims=True)
    return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_path")
    ap.add_argument("--out", default="reports/near_duplicate_audit.json")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    with zipfile.ZipFile(args.zip_path) as z:
        names = sorted(n for n in z.namelist() if re.search(r"dataset_81_[12]/", n) and n.lower().endswith(EXTS))
    with Pool(args.workers, _init, (args.zip_path,)) as pool:
        data = {n: (md5, t) for n, md5, t in pool.imap_unordered(_load, names, 16)}

    seen: set[str] = set()
    uniq = [n for n in names if not (data[n][0] in seen or seen.add(data[n][0]))]
    X = np.stack([data[n][1] for n in uniq])
    y = np.array([label(n) for n in uniq])
    src = np.array([source(n) for n in uniq])
    pre = np.array([prefix(n) for n in uniq])
    F, M = unit(X), unit(X[:, :, ::-1, :])
    N = len(uniq)

    partner = {t: 0 for t in THRESHOLDS}
    same = {t: 0 for t in THRESHOLDS}
    total = {t: 0 for t in THRESHOLDS}
    parent = np.arange(N)

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return int(i)

    for s in range(0, N, 1000):
        sim = np.maximum(F[s:s + 1000] @ F.T, M[s:s + 1000] @ F.T)
        rows = np.arange(len(sim))
        sim[rows, rows + s] = -1
        eq = y[s:s + 1000, None] == y[None]
        for t in THRESHOLDS:
            h = sim > t
            partner[t] += int(h.any(1).sum())
            total[t] += int(h.sum())
            same[t] += int((h & eq).sum())
        for a, b in zip(*np.nonzero(sim > 0.98)):
            ra, rb = find(int(a) + s), find(int(b))
            if ra != rb:
                parent[ra] = rb

    flip, rest = np.where(pre == "flip")[0], np.where(~np.isin(pre, ["flip", "rotate"]))[0]
    mirror = (M[flip] @ F[rest].T).max(1)
    a, b = np.where(src == "dataset_81_2")[0], np.where(src == "dataset_81_1")[0]
    cross = (F[a] @ F[b].T).max(1)

    runs = []
    for s in range(5):
        o = np.arange(N) if s == 0 else np.random.default_rng(s).permutation(N)
        tr, tmp = train_test_split(o, test_size=0.30, random_state=42, stratify=y[o])
        _, te = train_test_split(tmp, test_size=0.50, random_state=42, stratify=y[tmp])
        sim = np.maximum(F[te] @ F[tr].T, M[te] @ F[tr].T)
        mx = sim.max(1)
        runs.append({
            **{f"test_with_train_partner_gt_{t}": round(float((mx > t).mean()), 4) for t in THRESHOLDS},
            "nearest_neighbour_accuracy_32x32": round(float((y[tr][sim.argmax(1)] == y[te]).mean()), 4),
        })

    out = {
        "method": "Korelasi Pearson thumbnail RGB 32x32, maksimum antara gambar asli dan cerminnya; rotasi tidak dicari",
        "raw_images": len(names),
        "md5_duplicates": len(names) - N,
        "md5_unique": N,
        "unique_by_filename_prefix": dict(Counter(pre.tolist())),
        "flip_files": len(flip),
        "flip_files_mirroring_another_file_gt_0.99": round(float((mirror > 0.99).mean()), 4),
        "images_with_partner": {str(t): round(partner[t] / N, 4) for t in THRESHOLDS},
        "partner_pair_same_label": {str(t): round(same[t] / max(total[t], 1), 4) for t in THRESHOLDS},
        "visual_groups_at_0.98": len({find(i) for i in range(N)}),
        "dataset_81_2_images": len(a),
        "dataset_81_2_with_partner_in_81_1_gt_0.99": int((cross > 0.99).sum()),
        "simulated_splits": runs,
        "note": "Split simulasi, bukan split asli notebook (daftar file per split tidak diekspor).",
    }
    Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
