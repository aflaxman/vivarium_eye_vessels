"""How much of a layout or of a network a picture of this pixel size can show as lines of their own: the length
of the centre lines after lines closer than a merge distance have become one (no instrument: geometry only).

    run.sh merged.py      -> out/merged.json

The centre lines (projected; for a network the pieces whose bed-coded middle lies in the slab) are drawn on the
fine grid (a quarter of a pixel, 2.47 um), widened by half the merge distance, thinned to one pixel again and
measured (cont_measures.set_measures, the same length rule as everywhere). Merge distance 0 is the drawing itself:
its length over the true length is the factor of the rule on this grid, and every length is divided by it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as K  # noqa: E402
import run_networks as N  # noqa: E402
import thin as T  # noqa: E402

R, F, cm = K.R, K.F, K.cm
MERGE_UM = (0.0, 10.0, 20.0, 30.0)


def raster(ax, ay, bx, by, n: int) -> np.ndarray:
    length = np.hypot(bx - ax, by - ay)
    k = np.maximum(2, np.ceil(length / 0.5).astype(int) + 1)
    idx = np.repeat(np.arange(len(ax)), k)
    first = np.cumsum(k) - k
    t = (np.arange(len(idx)) - first[idx]) / (k[idx] - 1)
    c = np.floor(ax[idx] + t * (bx[idx] - ax[idx])).astype(int)
    r = np.floor(ay[idx] + t * (by[idx] - ay[idx])).astype(int)
    ok = (c >= 0) & (c < n) & (r >= 0) & (r < n)
    img = np.zeros((n, n), dtype=bool)
    img[r[ok], c[ok]] = True
    return img


def disk(radius: int) -> np.ndarray:
    y, x = np.ogrid[-radius : radius + 1, -radius : radius + 1]
    return x * x + y * y <= radius * radius


REFINE = 2  # the drawing grid is this many times finer than the renderer's fine grid (2: 1.23 um); the planted test asked for it


def drawable(ax, ay, bx, by, pixels: int = 91) -> dict:
    """Length per area (mm/mm2) inside the region of the lines after merging at each distance of MERGE_UM."""
    n = (pixels * F.FINE + 2 * F.MARGIN) * REFINE
    f_um = K.UM / F.FINE / REFINE
    region = np.zeros((n, n), dtype=bool)
    region[F.MARGIN * REFINE : -F.MARGIN * REFINE, F.MARGIN * REFINE : -F.MARGIN * REFINE] = True
    img = raster(REFINE * np.asarray(ax), REFINE * np.asarray(ay), REFINE * np.asarray(bx), REFINE * np.asarray(by), n)
    out = {}
    for merge in MERGE_UM:
        radius = int(round(0.5 * merge / f_um))
        wide = ndi.binary_dilation(img, structure=disk(radius)) if radius > 0 else img
        skeleton = cm.prune_twigs(skeletonize(wide))
        out[f"{merge:g}"] = float(cm.set_measures(skeleton, region, f_um, 0)["length_mm_per_mm2"])
    return out


def true_length(ax, ay, bx, by, pixels: int = 91) -> float:
    mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
    lo, hi = F.MARGIN, F.MARGIN + pixels * F.FINE
    inside = (mx >= lo) & (mx < hi) & (my >= lo) & (my < hi)
    f_um = K.UM / F.FINE
    return float(np.hypot(bx - ax, by - ay)[inside].sum() * f_um * 1e-3 / (pixels * K.UM * 1e-3) ** 2)


def main() -> None:
    rows = []
    # hand layouts and their changes (regions beside the fovea)
    keys = [str(i) for i in range(1, 31) if str(i) not in K.ON_FOVEA]
    for key in keys:
        base = K.layout_of(key)
        for case in ("base", "add25", "add50", "add100", "less25"):
            lay = K.layout_case(base, case, int(key))
            g = (F.FINE * lay.ax + F.MARGIN, F.FINE * lay.ay + F.MARGIN, F.FINE * lay.bx + F.MARGIN, F.FINE * lay.by + F.MARGIN)
            rows.append({"what": "layout", "key": key, "case": case, "true": true_length(*g), **drawable(*g)})
    print("layouts done", flush=True)
    dev = F.region_device(R.device(K.DEVICE), 91)
    for eye in ("6001", "6002", "6003", "6004"):
        base = R.load_network(str(N.NETS / f"eye{eye}_3mm_fovea"))
        fovea = base.meta["anat"]["fovea"]
        for variant, target, nfl in (("as_is", None, True), ("no_nfl", None, False), ("thin20", 20.0, True), ("thin20_no_nfl", 20.0, False), ("thin10_no_nfl", 10.0, False)):
            net = base
            if target is not None:
                net, _ = T.thin_superficial(net, target, int(eye), R)
            if not nfl:
                net = R.apply_switches(net, nerve_fibre_bed=False)
            za, zb, _ = R.bed_code(net.nodes, net.segments)
            zm = 0.5 * (za + zb)
            slab = dev.slabs["superficial"]
            for place, (dx, dy) in N.PLACES.items():
                ax, ay, a_z, bx, by, b_z, _ = N.region_geometry(net, za, zb, (fovea[0] + dx, fovea[1] + dy), dev)
                mid = 0.5 * (a_z + b_z)
                pick = (mid >= slab[0]) & (mid < slab[1])
                g = (ax[pick], ay[pick], bx[pick], by[pick])
                rows.append({"what": "network", "key": f"{eye} {place}", "case": variant, "true": true_length(*g), **drawable(*g)})
        print("eye", eye, "done", flush=True)
    summary = {}
    for what in ("layout", "network"):
        for case in dict.fromkeys(r["case"] for r in rows if r["what"] == what):
            sel = [r for r in rows if r["what"] == what and r["case"] == case]
            true = float(np.mean([r["true"] for r in sel]))
            factor = float(np.mean([r["0"] for r in sel]) / true)
            summary[f"{what} {case}"] = {"n": len(sel), "true_mm_per_mm2": true, "rule_factor": factor, **{f"merged_at_{m:g}_um": float(np.mean([r[f"{m:g}"] for r in sel]) / factor) for m in MERGE_UM}}
            print(what, case, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in summary[f"{what} {case}"].items()}, flush=True)
    (K.OUT / "merged.json").write_text(json.dumps({"grid_um": K.UM / F.FINE / REFINE, "summary": summary, "rows": rows}, indent=1) + "\n")


def test() -> dict:
    """Planted: pairs of parallel lines across the region, 60 um between the pairs' middles ... a pair's two lines
    d apart. Known: merged at m the pair is one line if d <= m and two if d > m (each line is widened by m / 2)."""
    n_pairs, pixels = 9, 91
    side = pixels * F.FINE
    f_um = K.UM / F.FINE
    out = {}
    for angle in (0.0, 27.0):
        for d_um in (8.0, 16.0, 26.0, 36.0, 46.0):
            ax, ay, bx, by = [], [], [], []
            t = np.radians(angle)
            for k in range(n_pairs):
                for off in (-0.5 * d_um, 0.5 * d_um):
                    c = F.MARGIN + (k + 0.5) * side / n_pairs + off / f_um  # distance of the line from the frame, along its normal
                    # a long line with normal (sin t, cos t) through the point c along that normal from the corner
                    px, py = F.MARGIN + (c - F.MARGIN) * np.sin(t) + 0.5 * side * (1 - np.sin(t)) * 0, c
                    ux, uy = np.cos(t), -np.sin(t)
                    ax.append(F.MARGIN + 0.5 * side - 3 * side * ux), ay.append(py - 3 * side * uy)
                    bx.append(F.MARGIN + 0.5 * side + 3 * side * ux), by.append(py + 3 * side * uy)
            g = tuple(np.array(v, dtype=float) for v in (ax, ay, bx, by))
            got = drawable(*g)
            one = got["0"] / 2.0  # the length of the single lines (two a pair at distance 0)
            out[f"angle {angle:g}, pair {d_um:g} um apart"] = {m: round(got[m] / one, 3) for m in got}
    expect = {8.0: {"10": 1, "20": 1, "30": 1}, 16.0: {"10": 2, "20": 1, "30": 1}, 26.0: {"10": 2, "20": 2, "30": 1}, 36.0: {"10": 2, "20": 2, "30": 2}, 46.0: {"10": 2, "20": 2, "30": 2}}
    passed = True
    for key, got in out.items():
        d_um = float(key.split("pair ")[1].split(" ")[0])
        for m, lines in expect[d_um].items():
            ok = abs(got[m] - lines) < 0.12
            passed &= ok
            got[f"expected_{m}"] = lines
    out["passed"] = bool(passed)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        result = test()
        (K.OUT / "test_merged.json").write_text(json.dumps(result, indent=1) + "\n")
        for k, v in result.items():
            print(k, v)
    else:
        main()
