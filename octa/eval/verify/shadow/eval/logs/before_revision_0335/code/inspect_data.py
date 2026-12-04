"""Look at the raw files of every data set: mode, size, value range, label values.

Run with: python -I inspect_data.py
Nothing is executed from the data folders; files are opened as images only.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

OCTA = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
)


def describe(folder: Path, limit: int = 0) -> None:
    files = sorted(p for p in folder.iterdir() if p.is_file())
    if limit:
        files = files[:limit]
    modes: Counter = Counter()
    sizes: Counter = Counter()
    formats: Counter = Counter()
    n_values = []
    mins, maxs, means = [], [], []
    uniq_all: Counter = Counter()
    for p in files:
        try:
            im = Image.open(p)
        except Exception as exc:  # noqa: BLE001
            print("   cannot open", p.name, exc)
            continue
        modes[im.mode] += 1
        sizes[im.size] += 1
        formats[im.format] += 1
        a = np.asarray(im)
        mins.append(a.min())
        maxs.append(a.max())
        means.append(float(a.mean()))
        u = np.unique(a)
        n_values.append(len(u))
        if len(u) <= 6:
            for v in u.tolist():
                uniq_all[v] += 1
    print(
        f"{folder.relative_to(OCTA)}: n={len(files)} formats={dict(formats)} modes={dict(modes)} "
        f"sizes={dict(sizes)} min={min(mins)} max={max(maxs)} mean={np.mean(means):.2f} "
        f"n_values(min,median,max)=({min(n_values)},{int(np.median(n_values))},{max(n_values)}) "
        f"small-palette values={dict(sorted(uniq_all.items()))}"
    )


def main() -> None:
    g = OCTA / "data/giarratano_edinburgh/unpacked"
    describe(g / "original_images")
    describe(g / "segmented_images")
    r = OCTA / "restricted/rose/unpacked/ROSE"
    for slab in ("SVC", "DVC", "SVC_DVC"):
        for part in ("train", "test"):
            for kind in sorted((r / "ROSE-1" / slab / part).iterdir()):
                describe(kind)
    for part in ("train", "test"):
        for kind in ("original", "gt"):
            describe(r / "ROSE-2" / part / kind, limit=10)
    ro = OCTA / "restricted/rose_o/unpacked/ROSE-O"
    for part in ("train", "test"):
        for kind in ("gt/FAZ", "gt/vessel", "img/IVC", "img/SVC", "img/DVC"):
            describe(ro / part / kind)
    f = OCTA / "research/repos/octa-frnet/dataset"
    for name in ("OCTA500_3M", "OCTA500_6M"):
        for part in ("train", "val", "test"):
            for kind in ("image", "label"):
                describe(f / name / part / kind)
    for part in ("train_manual", "val", "test"):
        for kind in ("image", "label"):
            describe(f / "ROSSA" / part / kind, limit=20)
    k = OCTA / "data/kreitner_synthetic/raw/OCTA-seg/datasets"
    describe(k / "images", limit=40)
    describe(k / "labels", limit=10)
    describe(k / "background_images", limit=10)


if __name__ == "__main__":
    sys.exit(main())
