"""Are the pieces of a real bed that run across its rows dimmer than the rows? (mechanism c on a real layout)

The layout is the hand tracing of a real region (Giarratano, development part); the brightness is read from
the real picture under it, and from renderings of the same tracing (in which every traced capillary has one
lumen and full flow: the control).

For every pixel of the tracing's skeleton whose traced width is up to three pixels (a capillary): its
direction (principal axis of the skeleton pixels within 3 px), the main direction of its block of 300 um
(vector mean of the doubled directions of the block's capillary pixels) and the block's alignment (length
of that mean, 0 to 1). In blocks with an alignment of at least `LEAST`: pixels within 30 degrees of the main
direction are "along", those more than 60 degrees from it "across". Reported per picture: the median
brightness (picture smoothed with 0.5 px, over its 99th percentile) of the two classes, their ratio, the
share of the capillary length in each class, and the share of each class under 0.3 W.

Test: test_cross_dim.py (a ladder whose rungs are at 0.6 of its rails; one whose rungs are as bright).

    python cross_dim.py        -> out/cross_dim.json and a table
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
LEAST = 0.3
BLOCK = 30


def directions(skel: np.ndarray, reach: int = 3) -> np.ndarray:
    """Angle (radians, modulo pi) of the line through every skeleton pixel; NaN where it has no neighbours."""
    rows, cols = np.nonzero(skel)
    out = np.full(skel.shape, np.nan)
    pad = np.pad(skel, reach)
    for r, c in zip(rows, cols):
        window = pad[r : r + 2 * reach + 1, c : c + 2 * reach + 1]
        rr, cc = np.nonzero(window)
        if len(rr) < 3:
            continue
        y, x = rr - reach, cc - reach
        near = y * y + x * x <= reach * reach
        y, x = y[near].astype(float), x[near].astype(float)
        sxx, syy, sxy = (x * x).mean() - x.mean() ** 2, (y * y).mean() - y.mean() ** 2, (x * y).mean() - x.mean() * y.mean()
        out[r, c] = 0.5 * np.arctan2(2.0 * sxy, sxx - syy)
    return out


def measure(label: np.ndarray, picture: np.ndarray, least: float = LEAST, block: int = BLOCK) -> dict:
    label = np.asarray(label, bool)
    skel = skeletonize(label)
    width = ndi.distance_transform_edt(label)
    thin = skel & (width <= 1.5)
    angle = directions(skel)
    bright = ndi.gaussian_filter(np.asarray(picture, float), 0.5) / float(np.percentile(picture, 99.0))
    along_v, across_v = [], []
    blocks, aligned = 0, 0
    h, w = label.shape
    for r0 in range(0, h - block + 1, block):
        for c0 in range(0, w - block + 1, block):
            sl = (slice(r0, r0 + block), slice(c0, c0 + block))
            pick = thin[sl] & np.isfinite(angle[sl])
            if pick.sum() < 15:
                continue
            a = angle[sl][pick]
            mean = np.exp(2j * a).mean()
            blocks += 1
            if abs(mean) < least:
                continue
            aligned += 1
            off = np.abs(np.angle(np.exp(2j * a) / (mean / abs(mean)))) / 2.0  # 0 .. pi/2 from the main direction
            b = bright[sl][pick]
            along_v.append(b[off <= np.radians(30.0)])
            across_v.append(b[off >= np.radians(60.0)])
    out = {"blocks": blocks, "aligned_blocks": aligned}
    if along_v:
        along, across = np.concatenate(along_v), np.concatenate(across_v)
        out.update({"along_pixels": int(len(along)), "across_pixels": int(len(across))})
        if len(along) >= 20 and len(across) >= 20:
            out.update({"along_median": float(np.median(along)), "across_median": float(np.median(across)), "across_over_along": float(np.median(across) / np.median(along)),
                        "along_under_0.3": float(np.mean(along < 0.3)), "across_under_0.3": float(np.mean(across < 0.3)), "across_share_of_length": float(len(across) / (len(along) + len(across)))})
    return out


def main() -> None:
    import pictures as pc

    rd = pc.rd
    items = {i["key"]: i for i in pc.giarratano()}
    rows = []
    renders = HERE / "work" / "renders" / "angiovue_3mm"
    tiles = {}
    for k in range(4):
        meta = json.loads((HERE / "work" / "nets" / f"tracing_{k}_3.json").read_text())
        for key, t in meta["tiles"].items():
            tiles[key] = (k, t["row0"], t["col0"])
    for key, item in sorted(items.items(), key=lambda kv: int(kv[0])):
        label = np.asarray(Image.open(item["label"]).convert("L")) > 127
        real = rd.read_grey(item["slabs"]["superficial"])
        row = {"key": key, "real": measure(label, real)}
        k, r0, c0 = tiles[key]
        for variant in ("A0", "VL"):
            f = renders / variant / f"tracing_{k}_3__s1__superficial.png"
            if f.exists():
                row[variant] = measure(label, rd.read_grey(f)[r0 : r0 + 91, c0 : c0 + 91])
        rows.append(row)
    (HERE / "out" / "cross_dim.json").write_text(json.dumps(rows, indent=1) + "\n")
    for name in ("real", "A0", "VL"):
        got = [r[name] for r in rows if name in r and "across_over_along" in r[name]]
        if not got:
            continue
        med = lambda k: float(np.median([g[k] for g in got]))  # noqa: E731
        sd = float(np.std([g["across_over_along"] for g in got], ddof=1))
        print(f"{name}: regions {len(got)}; aligned blocks {sum(g['aligned_blocks'] for g in got)} of {sum(g['blocks'] for g in got)}; along {med('along_median'):.3f} W, across {med('across_median'):.3f} W, across over along {med('across_over_along'):.3f} (SD between regions {sd:.3f}); under 0.3 W: along {med('along_under_0.3'):.3f}, across {med('across_under_0.3'):.3f}; across pieces are {med('across_share_of_length'):.3f} of the classed length")


if __name__ == "__main__":
    main()
