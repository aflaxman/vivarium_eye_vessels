"""Check 2, the deep label as the harness trains on it, and the line labels after thinning.

    EVAL_PY -I -B 04b_ring_cover.py

Hypothesis D1: the harness grows the deep centre lines by one pixel (3 x 3) for training. Where lines lie
two or three pixels apart the grown label is a solid band, not vessels. Measured, the same way on the 25
ROSE-1 deep training labels (through the harness's loader; numbers only) and on every simulated deep set:

  ring          the pixels that lie, in their direction from the centre of the label (centroid of its
                convex hull; 36 directions, smoothed over three), between the innermost line and 245 um
                beyond it
  cover         share of the ring that the grown label covers
  gaps          the unmarked pieces of the ring (connected, 4-neighbours): their median size in pixels
                and the share of the ring's unmarked area that lies in pieces of 9 px or more (a mesh
                whose holes a network can still see has large pieces)

And for every line label (superficial and deep): its length after thinning to one pixel, because the
stored lines are not one pixel wide everywhere and a length counted on them is too long.
Writes out/ring_cover.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from skimage.morphology import convex_hull_image, thin  # noqa: E402

import checklib as cl  # noqa: E402

sys.path.insert(0, str(cl.EVAL_CODE))
import datasets  # noqa: E402

SECTORS, REACH_UM = 36, 245.0


def ring_cover(lines: np.ndarray) -> dict:
    if lines.sum() < 20:
        return {}
    hull = convex_hull_image(lines)
    cy, cx = ndi.center_of_mass(hull)
    yy, xx = np.indices(lines.shape)
    radius = np.hypot(yy - cy, xx - cx) * cl.UM
    sector = np.minimum((np.arctan2(-(yy - cy), xx - cx) % (2 * np.pi) / (2 * np.pi) * SECTORS).astype(int), SECTORS - 1)
    inner = np.full(SECTORS, np.nan)
    for k in range(SECTORS):
        pick = lines & (sector == k)
        if pick.any():
            inner[k] = radius[pick].min()
    have = np.isfinite(inner)
    if have.sum() < SECTORS // 2:
        return {}
    edge = ndi.uniform_filter1d(np.where(have, inner, np.nanmedian(inner)), 3, mode="wrap")
    beyond = radius - edge[sector]
    ring = (beyond >= 0) & (beyond <= REACH_UM)
    grown = ndi.binary_dilation(lines, structure=np.ones((3, 3), bool))
    free = ring & ~grown
    labelled, count = ndi.label(free)
    sizes = np.bincount(labelled.ravel())[1:] if count else np.array([0])
    return dict(
        ring_share_of_picture=float(ring.mean()), cover=float((grown & ring).sum() / ring.sum()),
        lines_cover=float((lines & ring).sum() / ring.sum()),
        grown_label_inside_ring=float((grown & ring).sum() / grown.sum()),
        gap_pixels_median=float(np.median(sizes)), unmarked_area_in_gaps_of_9px_or_more=float(sizes[sizes >= 9].sum() / max(sizes.sum(), 1)),
        grown_fraction_of_picture=float(grown.mean()),
    )


def mean_of(rows: list[dict]) -> dict:
    rows = [r for r in rows if r]
    out = {"n": len(rows)}
    for k in (rows[0] if rows else {}):
        v = np.array([r[k] for r in rows], float)
        out[k] = dict(mean=float(v.mean()), sd=float(v.std()), min=float(v.min()), max=float(v.max()))
    return out


def main() -> None:
    result = {"ring": {}, "thinned": {}}
    result["ring"]["REAL rose1_dvc (train, 25)"] = mean_of([ring_cover(s.centre) for s in datasets.load("rose1_dvc", "train")])
    rows = []
    folder = datasets.paths.ROSE1 / "SVC" / "train"
    for s in datasets.load("rose1_svc", "train"):
        thick = datasets._mask(folder / "thick_gt" / f"{s.sid.split('_')[-1]}.tif")
        t = thin(s.centre)
        rows.append(dict(stored=cl.mm_per_mm2(cl.line_length_px(s.centre), s.centre.size), thinned=cl.mm_per_mm2(cl.line_length_px(t), t.size),
                         thinned_off_thick=cl.mm_per_mm2(cl.line_length_px(thin(s.centre & ~thick)), t.size), pixels_stored=float(s.centre.mean()), pixels_thinned=float(t.mean())))
    result["thinned"]["REAL rose1_svc thin (train, 25)"] = mean_of(rows)
    rows = []
    for s in datasets.load("rose1_dvc", "train"):
        t = thin(s.centre)
        rows.append(dict(stored=cl.mm_per_mm2(cl.line_length_px(s.centre), t.size), thinned=cl.mm_per_mm2(cl.line_length_px(t), t.size), pixels_stored=float(s.centre.mean()), pixels_thinned=float(t.mean())))
    result["thinned"]["REAL rose1_dvc (train, 25)"] = mean_of(rows)
    for name in cl.set_names():
        rows, ring_rows = [], []
        for sample in cl.ids(name):
            lines = cl.label(name, "thin", sample)
            if not lines.any():
                continue
            t = thin(lines)
            row = dict(stored=cl.mm_per_mm2(cl.line_length_px(lines), t.size), thinned=cl.mm_per_mm2(cl.line_length_px(t), t.size), pixels_stored=float(lines.mean()), pixels_thinned=float(t.mean()))
            if name.endswith("_svc"):
                thick = cl.label(name, "thick", sample)
                row["thinned_off_thick"] = cl.mm_per_mm2(cl.line_length_px(thin(lines & ~thick)), t.size)
                row["thick_or_thin"] = float((thick | lines).mean())
                row["thick_or_thinned"] = float((thick | t).mean())
            else:
                ring_rows.append(ring_cover(lines))
            rows.append(row)
        if rows:
            result["thinned"][name] = mean_of(rows)
        if ring_rows:
            result["ring"][name] = mean_of(ring_rows)
        print(name, "done", flush=True)
    cl.write_json(cl.OUT / "ring_cover.json", result)
    print("\nRING: ring share of the picture | share of the ring that the GROWN label covers (min - max) | that the lines cover | median gap px | unmarked area in gaps of 9 px or more | grown label, share of the picture")
    for name, e in result["ring"].items():
        print(f"  {name:28s} {e['ring_share_of_picture']['mean']:.3f} | {e['cover']['mean']:.2f} ({e['cover']['min']:.2f} - {e['cover']['max']:.2f}) | {e['lines_cover']['mean']:.2f} | "
              f"{e['gap_pixels_median']['mean']:.1f} | {e['unmarked_area_in_gaps_of_9px_or_more']['mean']:.2f} | {e['grown_fraction_of_picture']['mean']:.3f}")
    print("\nLINES: length stored | length after thinning (mm/mm2) | off thick after thinning | pixel fraction stored | thinned | thick or thin stored | with thinned lines")
    for name, e in result["thinned"].items():
        off = f"{e['thinned_off_thick']['mean']:.1f}" if "thinned_off_thick" in e else "-"
        union = f"{e['thick_or_thin']['mean']:.3f} | {e['thick_or_thinned']['mean']:.3f}" if "thick_or_thin" in e else "- | -"
        print(f"  {name:32s} {e['stored']['mean']:.1f} | {e['thinned']['mean']:.1f} | {off} | {e['pixels_stored']['mean']:.4f} | {e['pixels_thinned']['mean']:.4f} | {union}")


if __name__ == "__main__":
    main()
