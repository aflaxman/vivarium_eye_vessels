"""A toy builder for the test of the rule test: a square lattice of straight capillaries.

    toy_builder.py MODE SEED CX CY SIDE PREFIX

MODE  tissue   the lattice stands at absolute places and every lumen is a hash of the place: the same
               tissue in every field
      corner   the lattice starts at the corner of what the field saves (a pattern that hangs on the box)
      lumen    as `tissue`, but one piece in fifty takes its lumen from the centre of the field
      order    as `tissue`, but the pieces of a field are numbered and one in fifty takes its lumen from
               its number (a rule that depends on an order)
Pieces of 50 um on a lattice of 100 um; the files are those of the exchange format.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def mix(x: np.ndarray) -> np.ndarray:
    z = (x.astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15)) & np.uint64(0xFFFFFFFFFFFFFFFF)
    with np.errstate(over="ignore"):
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def main() -> None:
    mode, seed, cx, cy, side, prefix = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), Path(sys.argv[6])
    margin, step = 0.4, 0.05
    half = side / 2 + margin
    x0, y0 = cx - half, cy - half
    if mode == "corner":
        ix = np.arange(0, int(round(2 * half / step)) + 1)
        gx, gy = x0 + step * ix, y0 + step * ix
        name_x, name_y = np.round(gx / 1e-6).astype(np.int64), np.round(gy / 1e-6).astype(np.int64)
    else:
        ix = np.arange(int(np.floor((x0 - 0.2) / step)), int(np.ceil((x0 + 2 * half + 0.2) / step)) + 1)
        iy = np.arange(int(np.floor((y0 - 0.2) / step)), int(np.ceil((y0 + 2 * half + 0.2) / step)) + 1)
        gx, gy = step * ix, step * iy
        name_x, name_y = ix.astype(np.int64), iy.astype(np.int64)
    pieces = []  # (xa, ya, xb, yb, name)
    for i in range(len(gx)):
        for j in range(len(gy)):
            if i + 1 < len(gx) and name_y[j] % 2 == 0:  # along x on every second row
                pieces.append((gx[i], gy[j], gx[i + 1], gy[j], int(name_x[i]) * 1_000_003 + int(name_y[j]) * 7 + 1))
            if j + 1 < len(gy) and name_x[i] % 2 == 0:
                pieces.append((gx[i], gy[j], gx[i], gy[j + 1], int(name_x[i]) * 1_000_003 + int(name_y[j]) * 7 + 2))
    p = np.array([q[:4] for q in pieces])
    names = np.array([q[4] for q in pieces], dtype=np.int64)
    mid = 0.5 * (p[:, :2] + p[:, 2:])
    keep = (np.abs(np.round(mid[:, 0], 9) - cx) <= half) & (np.abs(np.round(mid[:, 1], 9) - cy) <= half)
    p, names = p[keep], names[keep]
    u = (mix(names.astype(np.uint64) ^ np.uint64(seed)) >> np.uint64(11)).astype(float) / float(1 << 53)
    radius = 0.003 + 0.0005 * u
    if mode == "lumen":
        pick = mix(names.astype(np.uint64)) % np.uint64(50) == 0
        radius[pick] = 0.003 + 0.0001 * abs(cx)
    if mode == "order":
        pick = np.arange(len(p)) % 50 == 0
        radius[pick] = 0.003 + 1e-9 * np.arange(len(p))[pick]
    pts = np.round(np.vstack([p[:, :2], p[:, 2:]]), 9)
    uniq, inverse = np.unique(pts, axis=0, return_inverse=True)
    inverse = inverse.ravel()
    nodes = pd.DataFrame({"x": uniq[:, 0], "y": uniq[:, 1], "depth": 0.03, "pressure": np.nan})
    nodes.index.name = "node"
    n = len(p)
    seg = pd.DataFrame({"a": inverse[:n], "b": inverse[n:], "radius": radius, "kind": np.int8(3), "bed": np.int8(1), "flow": np.nan, "speed": np.nan, "role": np.int8(1)})
    prefix.parent.mkdir(parents=True, exist_ok=True)
    nodes.to_parquet(f"{prefix}_nodes.parquet")
    seg.to_parquet(f"{prefix}_segments.parquet")
    Path(f"{prefix}.json").write_text(json.dumps({"seed": seed, "field": {"centre": [cx, cy], "side": side, "margin": margin}, "roles": ["drawn vessel", "capillary"], "anat": {"eye": {"caliber": 1.0, "vein_to_artery": 1.0}}}) + "\n")
    g = np.linspace(x0 - 0.1, x0 + 2 * half + 0.1, 21)
    h = np.linspace(y0 - 0.1, y0 + 2 * half + 0.1, 21)
    flat = lambda v: np.full((21, 21), v, np.float32)  # noqa: E731
    np.savez(f"{prefix}_layers.npz", x=g, y=h, z_nfl_gcl=flat(0.02), z_gcl_ipl=flat(0.06), z_ipl_inl=flat(0.10), z_inl_opl=flat(0.14), z_opl_onl=flat(0.17), z_rpe=flat(0.30))


if __name__ == "__main__":
    main()
