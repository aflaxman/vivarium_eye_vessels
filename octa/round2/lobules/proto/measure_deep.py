"""The pattern of a deep slab, by measures that a picture allows and that do not hang on brightness:
one code for real exports (OCTAGON, Topcon Triton, 36 healthy eyes, 3 mm, 320 px) and for networks drawn
by the copy of the instrument prototype "export" (preset triton_3mm; the deep slab holds the intermediate
and the deep bed, the cut that fits OCTAGON: see the text of ``see.py``), with every capillary and after
the crude loss of ``see.py``.

    python measure_deep.py real OUT.json
    python measure_deep.py network OUT.json PREFIX [PREFIX ...]

Every picture is first reduced to its pattern: smoothed (Gaussian of 1 px), less its local mean (Gaussian
of 6 px), and the 30 % of the pixels that stand highest above their surroundings are "bright"; so a
picture that is brighter or more contrasted as a whole measures the same. The avascular zone (a disc of
0.55 mm about the darkest place of the picture smoothed to 12 px) and a rim of 8 px are left out.

bright runs per mm        runs of bright pixels along rows and along columns, per mm of line.
skeleton                  length of the skeleton of the bright pixels per area (mm/mm2).
strokes                   pieces of the skeleton between junctions or ends of 30 um and more: median length (um),
                          length over chord, and pieces per mm2.
junctions per mm2         skeleton pixels with three or more neighbours (clusters).
direction, 50 and 120 um  coherence of the structure tensor of the smoothed picture gathered over a Gaussian
                          of 50 um and of 120 um: 0 where strokes run every way, 1 where all run one way.
                          A net of round cells is low at both; fans and combs are high at 50 um.
density over the field    SD over mean of the share of bright pixels in tiles of 0.3 mm.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "design" / "judging_instrument" / "measure_code"))
from measures import skeleton_length_px, trace_paths  # noqa: E402

BRIGHT_SHARE = 0.30


def pattern(img: np.ndarray, um: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(smoothed picture, bright pixels, valid pixels)."""
    g = np.asarray(img, float)
    smooth = ndi.gaussian_filter(g, 1.0)
    dark = ndi.gaussian_filter(g, 12.0)
    inner = dark[40:-40, 40:-40]
    row, col = np.unravel_index(int(np.argmin(inner)), inner.shape)
    rr, cc = np.mgrid[0 : g.shape[0], 0 : g.shape[1]]
    valid = np.hypot(rr - (row + 40), cc - (col + 40)) * um > 550.0
    valid[:8], valid[-8:], valid[:, :8], valid[:, -8:] = False, False, False, False
    local = smooth - ndi.gaussian_filter(g, 6.0)
    bright = (local > np.quantile(local[valid], 1.0 - BRIGHT_SHARE)) & valid
    return smooth, bright, valid


def coherence(smooth: np.ndarray, valid: np.ndarray, sigma_px: float) -> float:
    gx, gy = ndi.sobel(smooth, axis=1), ndi.sobel(smooth, axis=0)
    jxx, jyy, jxy = (ndi.gaussian_filter(v, sigma_px) for v in (gx * gx, gy * gy, gx * gy))
    value = np.sqrt((jxx - jyy) ** 2 + 4.0 * jxy**2) / np.maximum(jxx + jyy, 1e-12)
    return float(value[valid].mean())


def picture_measures(img: np.ndarray, um: float) -> dict:
    smooth, bright, valid = pattern(img, um)
    area_mm2 = valid.sum() * (um * 1e-3) ** 2
    out: dict = {}
    runs = []
    for axis in (0, 1):
        b = bright if axis == 1 else bright.T
        v = valid if axis == 1 else valid.T
        starts = b[:, 1:] & ~b[:, :-1] & v[:, 1:]
        runs.append(starts.sum() / (v.sum() * um * 1e-3))
    out["bright_runs_per_mm"] = float(np.mean(runs))
    out["bright_runs_rows_over_columns"] = float(runs[0] / max(runs[1], 1e-9))
    skeleton = skeletonize(bright)
    out["skeleton_mm_per_mm2"] = float(1e-3 * skeleton_length_px(skeleton) * um / area_mm2)
    lengths, ratio = [], []
    for path in trace_paths(skeleton, 2):
        length = np.hypot(*np.diff(path, axis=0).T).sum() * um
        chord = np.hypot(*(path[-1] - path[0])) * um
        if length >= 30.0 and chord > 0:
            lengths.append(length)
            ratio.append(length / chord)
    if lengths:
        out["stroke_length_um_median"] = float(np.median(lengths))
        out["stroke_length_over_chord_mean"] = float(np.mean(ratio))
        out["strokes_per_mm2"] = float(len(lengths) / area_mm2)
    neighbours = ndi.convolve(skeleton.astype(int), np.ones((3, 3), int), mode="constant") - 1
    _, n_junctions = ndi.label(skeleton & (neighbours >= 3), structure=np.ones((3, 3), int))
    out["junctions_per_mm2"] = float(n_junctions / area_mm2)
    out["direction_coherence_50um"] = coherence(smooth, valid, 50.0 / um)
    out["direction_coherence_120um"] = coherence(smooth, valid, 120.0 / um)
    tile = int(round(300.0 / um))
    shares = []
    for r in range(0, img.shape[0] - tile + 1, tile):
        for c in range(0, img.shape[1] - tile + 1, tile):
            if valid[r : r + tile, c : c + tile].all():
                shares.append(bright[r : r + tile, c : c + tile].mean())
    out["tile_density_sd_over_mean"] = float(np.std(shares) / max(np.mean(shares), 1e-9)) if len(shares) > 3 else float("nan")
    return out


def summarise(rows: list[dict]) -> dict:
    keys = [k for k in rows[0] if isinstance(rows[0][k], float)]
    return {k: {"median": float(np.nanmedian([r[k] for r in rows])), "q25": float(np.nanquantile([r[k] for r in rows], 0.25)), "q75": float(np.nanquantile([r[k] for r in rows], 0.75)),
                "least": float(np.nanmin([r[k] for r in rows])), "most": float(np.nanmax([r[k] for r in rows])), "pictures": len(rows)} for k in keys}


def show(title: str, summary: dict) -> None:
    print(title)
    for key, v in summary.items():
        print(f"   {key:36s} {v['median']:9.3f}   ({v['q25']:.3f} to {v['q75']:.3f}; {v['least']:.3f} to {v['most']:.3f}; n {v['pictures']})")


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "real":
        base = HERE.parents[2] / "data" / "octagon/unpacked/OCTAGON2.0/health_labeled"
        rows = []
        for path in sorted(base.rglob("angio3prof.tif")):
            with Image.open(path) as image:
                img = np.asarray(image.convert("L"))
            rows.append(picture_measures(img, 3000.0 / img.shape[0]))
        result = {"what": "OCTAGON healthy eyes, deep slab, 3 mm", "summary": summarise(rows), "by_picture": rows}
        show("real deep slabs (OCTAGON)", result["summary"])
    else:
        import see

        result = {}
        for name, loss in (("every_capillary", None), ("after_the_crude_loss", True)):
            rows = []
            for prefix in sys.argv[3:]:
                img = see.render(prefix, "triton_3mm", 1, loss=loss)["deep"]
                rows.append(dict(picture_measures(img, 3000.0 / img.shape[0]), network=Path(prefix).name))
            result[name] = {"summary": summarise(rows), "by_picture": rows}
            show(f"rendered deep slabs, {name.replace('_', ' ')}", result[name]["summary"])
        result["loss"] = see.LOSS
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
