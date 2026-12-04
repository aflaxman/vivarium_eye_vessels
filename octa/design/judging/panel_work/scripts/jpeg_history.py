"""Do the real files carry traces of JPEG compression?  (python -I)

Blockiness: mean absolute step across the 8-pixel block borders over the mean absolute step
inside blocks (1.0 = no trace).  Also the quantisation tables of the JPEG files and the share
of 8x8 DCT coefficients that are multiples of the table step (near 1 after a JPEG round trip).
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.fft import dctn

DATA = Path(sys.argv[1])


def blockiness(grey: np.ndarray) -> tuple[float, float]:
    g = grey.astype(float)
    dx = np.abs(np.diff(g, axis=1))  # step between column c and c+1
    dy = np.abs(np.diff(g, axis=0))
    cols = np.arange(dx.shape[1])
    rows = np.arange(dy.shape[0])
    bx = dx[:, cols % 8 == 7].mean() / dx[:, cols % 8 != 7].mean()
    by = dy[rows % 8 == 7, :].mean() / dy[rows % 8 != 7, :].mean()
    return float(bx), float(by)


def quantised_share(grey: np.ndarray, table: np.ndarray) -> float:
    """Share of the AC coefficients of the 8x8 blocks that lie within 0.25 of a multiple of the table step."""
    h, w = (grey.shape[0] // 8) * 8, (grey.shape[1] // 8) * 8
    blocks = grey[:h, :w].astype(float).reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3) - 128.0
    coefficient = dctn(blocks, axes=(2, 3), norm="ortho")
    ratio = coefficient / table[None, None]
    near = np.abs(ratio - np.round(ratio)) < 0.2
    pick = table[None, None] >= 3  # steps of 1 or 2 say nothing
    pick = np.broadcast_to(pick, near.shape)
    return float(near[pick].mean())


root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
tables = Counter()
first_table = None
rows = []
for path in sorted(root.glob("*/*/*/angio3*.tif")):
    with Image.open(path) as image:
        fmt = image.format
        if fmt == "JPEG":
            q = image.quantization
            key = tuple(tuple(v) for _, v in sorted(q.items()))
            tables[hashlib.sha256(repr(key).encode()).hexdigest()[:8]] += 1
            if first_table is None:
                first_table = q
                sampling = [layer[1:3] for layer in image.layer]
                print("JPEG tables:", {k: list(v)[:16] for k, v in q.items()}, "sampling", sampling)
        grey = np.asarray(image.convert("L"))
    rows.append((path, fmt, grey))
print("distinct JPEG table sets:", {k: v for k, v in tables.items() if isinstance(k, str)})
luma = np.array(first_table[0], float)
# Pillow gives tables in zigzag order for older versions, natural order for newer: try both
zigzag = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]
natural = luma.reshape(8, 8)
dezig = np.zeros(64)
dezig[zigzag] = luma
dezig = dezig.reshape(8, 8)
print("luma table as stored (8x8):\n", natural.astype(int))
for fmt in ("JPEG", "TIFF"):
    pick = [(p, g) for p, f, g in rows if f == fmt]
    b = np.array([blockiness(g) for _, g in pick])
    qn = np.array([quantised_share(g, natural) for _, g in pick])
    qz = np.array([quantised_share(g, dezig) for _, g in pick])
    print(f"OCTAGON {fmt}: n={len(pick)} blockiness x {b[:,0].mean():.3f} (min {b[:,0].min():.3f}, max {b[:,0].max():.3f}) y {b[:,1].mean():.3f} (min {b[:,1].min():.3f}, max {b[:,1].max():.3f}); quantised share natural {qn.mean():.3f} zigzag {qz.mean():.3f}")

table = json.loads(Path(sys.argv[2]).read_text())
good = {r["id"] for r in table if r["field"] == "3mm" and r["grades"].get("Global quality") == "Good"}
for tag in ("_SuperficialAngioEnface__", "_DeepAngioEnfaceProjectionRemoved__"):
    b, qn = [], []
    for part in ("AROMA_train", "AROMA_test"):
        for folder in sorted(p for p in (DATA / "aroma/unpacked" / part).iterdir() if p.is_dir()):
            if hashlib.sha256(folder.name.encode()).hexdigest()[:8] not in good:
                continue
            for p in folder.iterdir():
                if "(3mmx3mm)" in p.name and tag in p.name:
                    with Image.open(p) as image:
                        grey = np.asarray(image.convert("L"))
                    b.append(blockiness(grey))
                    qn.append(quantised_share(grey, natural))
    b = np.array(b)
    print(f"AROMA {tag}: n={len(b)} blockiness x {b[:,0].mean():.3f} ({b[:,0].min():.3f}..{b[:,0].max():.3f}) y {b[:,1].mean():.3f} ({b[:,1].min():.3f}..{b[:,1].max():.3f}); quantised share {np.mean(qn):.3f}")
rng = np.random.default_rng(0)
noise = rng.integers(0, 255, (320, 320)).astype(np.uint8)
print("reference, random image: blockiness", blockiness(noise), "quantised share", quantised_share(noise, natural))
