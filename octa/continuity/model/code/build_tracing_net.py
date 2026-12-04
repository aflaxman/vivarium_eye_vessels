"""Networks made of the hand tracings of real regions (Giarratano et al., regions 1 to 30: the development
part only), to be rendered through the chain. The layout of such a network is a real one, as a hand saw it
in a real picture; only the instrument is then the model's. What it is not: it has one depth (50 um under a
flat inner surface, in a flat layer model), every traced capillary has a lumen of 6.5 um, and the hand joined
what was bright (the colleague: 8 % of its length has no line of its own).

Nine regions per network, laid as tiles on the pixel grid of the AngioVue 3 mm preset (304 px): the tile of
row i and column j covers the pixels 5 + 101 i ... 95 + 101 i and 5 + 101 j ... 95 + 101 j, so that a rendered
tile lies pixel on pixel over the real region.

Centre lines: the skeleton of the tracing; pixels joined to their 4-neighbours and to diagonal neighbours
that share no 4-neighbour with them; places of pixels with two neighbours smoothed once along the line
(half of the pixel, a quarter of each neighbour), so that a line is no staircase. Lumen: 6.5 um where the
tracing is up to three pixels wide (distance to the ground at the skeleton up to 1.5 px), else the traced
width less 14 um (the widening of a wide vessel by beam and smoothing), not under 6.5 um.

    python build_tracing_net.py      -> work/nets/tracing_<k>_3_{nodes,segments}.parquet, .json, _layers.npz, k = 0..3
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import pictures as pc  # noqa: E402

NETS = HERE / "work" / "nets"
PITCH = 3.0 / 304
OFFSETS = (5, 106, 207)
ROLES = ["drawn vessel", "precapillary arteriole", "postcapillary venule", "capillary", "terminal ring", "collecting venule", "descending arteriole", "ascending venule", "capillary between beds", "radial peripapillary capillary", "border arcade"]


def region_graph(label: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Nodes (col, row in pixels, centres at +0.5), pairs of joined nodes, and the lumen (um) of every pair."""
    skel = skeletonize(label)
    half = ndi.distance_transform_edt(label)
    rows, cols = np.nonzero(skel)
    index = -np.ones(label.shape, dtype=np.int64)
    index[rows, cols] = np.arange(len(rows))
    pairs = []
    h, w = label.shape
    for r, c in zip(rows, cols):
        i = index[r, c]
        for dr, dc in ((0, 1), (1, 0)):
            rr, cc = r + dr, c + dc
            if rr < h and cc < w and skel[rr, cc]:
                pairs.append((i, index[rr, cc]))
        for dr, dc in ((1, 1), (1, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < h and 0 <= cc < w and skel[rr, cc] and not skel[r, cc] and not skel[rr, c]:
                pairs.append((i, index[rr, cc]))
    pairs = np.asarray(pairs, dtype=np.int64).reshape(-1, 2)
    pos = np.stack([cols + 0.5, rows + 0.5], axis=1).astype(float)
    degree = np.bincount(pairs.ravel(), minlength=len(pos))
    total = np.zeros_like(pos)
    np.add.at(total, pairs[:, 0], pos[pairs[:, 1]])
    np.add.at(total, pairs[:, 1], pos[pairs[:, 0]])
    two = degree == 2
    smooth = pos.copy()
    smooth[two] = 0.5 * pos[two] + 0.25 * total[two]
    width_px = half[rows, cols]
    px_um = 1000.0 * PITCH
    lumen = np.where(width_px <= 1.5, 6.5, np.maximum(6.5, (2.0 * width_px - 1.0) * px_um - 14.0))
    return smooth, pairs, 0.5 * (lumen[pairs[:, 0]] + lumen[pairs[:, 1]])


def main() -> None:
    items = {item["key"]: item for item in pc.giarratano()}
    keys = sorted(items, key=int)
    assert all(1 <= int(k) <= 30 for k in keys) and len(keys) == 30
    flat = {"x": np.linspace(-1.9, 1.9, 191), "y": np.linspace(-1.9, 1.9, 191)}
    for name, z in (("z_nfl_gcl", 0.030), ("z_gcl_ipl", 0.070), ("z_ipl_inl", 0.110), ("z_inl_opl", 0.150), ("z_opl_onl", 0.190), ("z_rpe", 0.300)):
        flat[name] = np.full((191, 191), z, dtype=np.float32)
    for k in range(4):
        chosen = keys[9 * k : 9 * k + 9]
        if not chosen:
            continue
        xs, ys, a_all, b_all, radius, tiles = [], [], [], [], [], {}
        count = 0
        for n, key in enumerate(chosen):
            i, j = divmod(n, 3)
            label = np.asarray(Image.open(items[key]["label"]).convert("L")) > 127
            assert label.shape == (91, 91)
            pos, pairs, lumen = region_graph(label)
            xs.append(-1.5 + (OFFSETS[j] + pos[:, 0]) * PITCH)
            ys.append(1.5 - (OFFSETS[i] + pos[:, 1]) * PITCH)
            a_all.append(pairs[:, 0] + count)
            b_all.append(pairs[:, 1] + count)
            radius.append(lumen / 2000.0)
            count += len(pos)
            tiles[key] = {"row0": OFFSETS[i], "col0": OFFSETS[j], "traced_share": float(label.mean()), "skeleton_pixels": int(len(pos))}
        nodes = pd.DataFrame({"x": np.concatenate(xs), "y": np.concatenate(ys), "depth": 0.050, "pressure": np.nan})
        r = np.concatenate(radius)
        seg = pd.DataFrame({"a": np.concatenate(a_all), "b": np.concatenate(b_all), "radius": r, "kind": np.int8(0), "bed": np.int8(1), "flow": np.nan, "speed": np.nan,
                            "role": np.where(r * 2000.0 > 10.0, 0, 3).astype(np.int8), "unit": np.int32(-1), "link": np.int32(-1)})
        net = f"tracing_{k}_3"
        nodes.to_parquet(NETS / f"{net}_nodes.parquet")
        seg.to_parquet(NETS / f"{net}_segments.parquet")
        np.savez(NETS / f"{net}_layers.npz", **flat)
        (NETS / f"{net}.json").write_text(json.dumps({"what": "hand tracings of real regions (Giarratano, development part) as a network of one depth", "field": {"centre": [0.0, 0.0], "side": 3.0}, "roles": ROLES, "tiles": tiles}, indent=1))
        length = np.hypot(nodes["x"].to_numpy()[seg["a"]] - nodes["x"].to_numpy()[seg["b"]], nodes["y"].to_numpy()[seg["a"]] - nodes["y"].to_numpy()[seg["b"]]).sum()
        print(f"{net}: regions {chosen}, {len(nodes)} nodes, {len(seg)} pieces, {length:.1f} mm of line ({length / (len(chosen) * (91 * PITCH) ** 2):.1f} mm/mm2), wide pieces {int((seg['role'] == 0).sum())}")


if __name__ == "__main__":
    main()
