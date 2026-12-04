"""Check 2 (label policies): what each stored label marks, beside what the real label marks, by one code.

    EVAL_PY -I -B 04_policies.py        (EVAL_PY: the interpreter of the harness's environment)

The real labels are read through the harness's loaders (read only; -B: no bytecode is written under
eval/). Only the TRAINING parts are measured (Giarratano files 1-21, ROSE-1 train folder 01-25,
OCTA-500 eyes 10301-10440): the protocol (section 6) forbids measuring validation and test parts for
anything a label rule could be set by, and a check has no need of them.

Measures, the same function for a simulated and a real label:
  mask labels (strokes)
    fraction            share of pixels marked
    skeleton            length of the label's skeleton, mm per mm2 of picture
    width               area over skeleton length, px; and the local width along the skeleton
                        (2 x distance to the background - 1): median, share of the skeleton that is
                        1-2 px, 3-4 px, 5 px or more wide
    opened3             share of the marked area that an opening with a 3 x 3 square keeps (strokes
                        at least 3 px wide everywhere), a width measure that needs no skeleton
  line labels
    fraction, length (mm per mm2), share of the line pixels that thinning removes (0 for lines one
    pixel wide), into how many connected pieces the lines fall and how long the pieces are, and for
    the superficial ROSE policy the length on and off the thick label
  the deep ring
    about the centroid of the convex hull of the lines, 36 directions: radius of the innermost line
    (edge of the zone), reach of the lines beyond it (50, 90, 95 % of the line pixels), line length
    per area of the ring (edge to edge + 245 um), offset of the centre from the middle of the picture

Numbers only are written (out/policies.json); no real image or label is copied.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from skimage.morphology import convex_hull_image, skeletonize, thin  # noqa: E402

import checklib as cl  # noqa: E402

sys.path.insert(0, str(cl.EVAL_CODE))
import datasets  # noqa: E402  (the harness's loaders; read only)

SECTORS = 36
REACH_UM = 245.0


def mask_numbers(mask: np.ndarray, valid: np.ndarray | None = None) -> dict:
    pixels = mask.size if valid is None else int(valid.sum())
    marked = mask if valid is None else mask & valid
    skeleton = skeletonize(mask)
    length = cl.line_length_px(skeleton)
    local = 2.0 * ndi.distance_transform_edt(mask)[skeleton] - 1.0
    opened = ndi.binary_opening(mask, structure=np.ones((3, 3), bool))
    return dict(
        fraction=float(marked.sum() / pixels),
        skeleton_mm_per_mm2=cl.mm_per_mm2(length, mask.size),
        width_px=float(mask.sum() / length) if length > 0 else 0.0,
        local_width_median=float(np.median(local)) if local.size else 0.0,
        share_1_2px=float((local < 2.5).mean()) if local.size else 0.0,
        share_3_4px=float(((local >= 2.5) & (local < 4.5)).mean()) if local.size else 0.0,
        share_5px_up=float((local >= 4.5).mean()) if local.size else 0.0,
        opened3=float(opened.sum() / max(mask.sum(), 1)),
    )


def line_numbers(lines: np.ndarray, valid: np.ndarray | None = None) -> dict:
    pixels = lines.size if valid is None else int(valid.sum())
    marked = lines if valid is None else lines & valid
    thinned = thin(lines)
    out = dict(
        fraction=float(marked.sum() / pixels),
        mm_per_mm2=cl.mm_per_mm2(cl.line_length_px(lines), lines.size),
        removed_by_thinning=float(1.0 - thinned.sum() / max(lines.sum(), 1)),
        grown_fraction=float(ndi.binary_dilation(lines, structure=np.ones((3, 3), bool)).mean()),
    )
    out.update(pieces(lines))
    return out


def pieces(lines: np.ndarray, prefix: str = "") -> dict:
    """Into how many connected pieces (8-neighbours) the lines fall, and how long the pieces are: a
    grader traces a capillary from branch to branch, a rule that picks segments one by one leaves dashes."""
    labelled, count = ndi.label(lines, structure=np.ones((3, 3), int))
    if count == 0:
        return {prefix + "pieces_per_mm2": 0.0}
    sizes = np.bincount(labelled.ravel())[1:]
    area_mm2 = lines.size * (cl.UM / 1000.0) ** 2
    return {
        prefix + "pieces_per_mm2": float(count / area_mm2),
        prefix + "piece_pixels_median": float(np.median(sizes)),
        prefix + "share_of_pixels_in_pieces_under_10px": float(sizes[sizes < 10].sum() / sizes.sum()),
        prefix + "share_of_pixels_in_largest_piece": float(sizes.max() / sizes.sum()),
    }


def ring_numbers(lines: np.ndarray) -> dict:
    """Geometry of lines traced round a zone (the ROSE-1 deep label and the simulated deep label)."""
    out = dict(line_pixels=int(lines.sum()))
    if lines.sum() < 20:
        return out
    hull = convex_hull_image(lines)
    cy, cx = ndi.center_of_mass(hull)
    ys, xs = np.nonzero(lines)
    radius = np.hypot(ys - cy, xs - cx) * cl.UM
    sector = np.minimum((np.arctan2(-(ys - cy), xs - cx) % (2 * np.pi) / (2 * np.pi) * SECTORS).astype(int), SECTORS - 1)
    inner = np.full(SECTORS, np.nan)
    for k in range(SECTORS):
        if (sector == k).any():
            inner[k] = radius[sector == k].min()
    have = np.isfinite(inner)
    out.update(directions_with_lines=int(have.sum()), centre_offset_um=float(np.hypot(cy - (lines.shape[0] - 1) / 2, cx - (lines.shape[1] - 1) / 2) * cl.UM),
               hull_fraction=float(hull.mean()))
    if have.sum() < SECTORS // 2:
        return out
    edge = ndi.uniform_filter1d(np.where(have, inner, np.nanmedian(inner)), 3, mode="wrap")
    beyond = radius - edge[sector]
    r0 = float(np.median(edge))
    ring_area_mm2 = np.pi * ((r0 + REACH_UM) ** 2 - r0**2) / 1e6
    inside = beyond <= REACH_UM
    out.update(
        edge_um=r0, edge_um_min=float(edge.min()), edge_um_max=float(edge.max()),
        reach_p50_um=float(np.percentile(beyond, 50)), reach_p90_um=float(np.percentile(beyond, 90)), reach_p95_um=float(np.percentile(beyond, 95)),
        share_of_line_pixels_within_245um=float(inside.mean()),
        # length of the lines inside the ring over the area of the ring (pixels of line as a proxy for which part is inside)
        mm_per_mm2_of_ring=float(cl.line_length_px(lines) * float(inside.mean()) * cl.UM / 1000.0 / ring_area_mm2),
    )
    return out


def mean_sd(rows: list[dict]) -> dict:
    keys = sorted({k for r in rows for k in r})
    out = {"n": len(rows)}
    for k in keys:
        values = np.array([r[k] for r in rows if k in r and r[k] is not None], dtype=float)
        if values.size:
            out[k] = dict(mean=float(values.mean()), sd=float(values.std()), median=float(np.median(values)), min=float(values.min()), max=float(values.max()), n=int(values.size))
    return out


def real_labels() -> dict:
    out = {}
    rows = [mask_numbers(s.target) for s in datasets.load("giarratano", "train")]
    out["giarratano all (train, 21 regions of 91 px)"] = mean_sd(rows)
    rows = [mask_numbers(s.target) for s in datasets.load("octa500_3m", "train")]
    out["octa500 large (train, 140 eyes)"] = mean_sd(rows)
    folder = datasets.paths.ROSE1 / "SVC" / "train"
    thick_rows, thin_rows, union_rows = [], [], []
    for s in datasets.load("rose1_svc", "train"):
        sid = s.sid.split("_")[-1]
        thick = datasets._mask(folder / "thick_gt" / f"{sid}.tif")
        thin_gt = s.centre
        thick_rows.append(mask_numbers(thick, s.valid))
        row = line_numbers(thin_gt, s.valid)
        row["mm_per_mm2_off_thick"] = cl.mm_per_mm2(cl.line_length_px(thin_gt & ~thick), thin_gt.size)
        row["mm_per_mm2_on_thick"] = cl.mm_per_mm2(cl.line_length_px(thin_gt & thick), thin_gt.size)
        row["share_of_pixels_on_thick"] = float((thin_gt & thick).sum() / max(thin_gt.sum(), 1))
        row.update(pieces(thin_gt & ~ndi.binary_dilation(thick, structure=np.ones((3, 3), bool)), "off_thick_"))
        thin_rows.append(row)
        union_rows.append(dict(fraction=float((s.target & s.valid).sum() / s.valid.sum()), equals_thick_or_thin=float(np.array_equal(s.target, thick | thin_gt))))
    out["rose1_svc thick (train, 25)"] = mean_sd(thick_rows)
    out["rose1_svc thin (train, 25)"] = mean_sd(thin_rows)
    out["rose1_svc thick or thin (train, 25)"] = mean_sd(union_rows)
    rows = []
    for s in datasets.load("rose1_dvc", "train"):
        row = line_numbers(s.centre, s.valid)
        row.update(ring_numbers(s.centre))
        rows.append(row)
    out["rose1_dvc thin (train, 25)"] = mean_sd(rows)
    return out


def simulated(name: str) -> dict:
    out = {}
    samples = cl.ids(name)
    if name.endswith("_svc"):
        rows = {k: [] for k in ("all", "large", "thick", "thin", "thick or thin")}
        for sample in samples:
            labels = {k: cl.label(name, k, sample) for k in cl.SVC_LABELS}
            for k in ("all", "large", "thick"):
                rows[k].append(mask_numbers(labels[k]))
            row = line_numbers(labels["thin"])
            row["mm_per_mm2_off_thick"] = cl.mm_per_mm2(cl.line_length_px(labels["thin"] & ~labels["thick"]), labels["thin"].size)
            row["mm_per_mm2_on_thick"] = cl.mm_per_mm2(cl.line_length_px(labels["thin"] & labels["thick"]), labels["thin"].size)
            row["share_of_pixels_on_thick"] = float((labels["thin"] & labels["thick"]).sum() / max(labels["thin"].sum(), 1))
            row.update(pieces(labels["thin"] & ~ndi.binary_dilation(labels["thick"], structure=np.ones((3, 3), bool)), "off_thick_"))
            rows["thin"].append(row)
            rows["thick or thin"].append(dict(fraction=float((labels["thick"] | labels["thin"]).mean())))
        for k, v in rows.items():
            out[k] = mean_sd(v)
    else:
        rows = []
        for sample in samples:
            lines = cl.label(name, "thin", sample)
            row = line_numbers(lines)
            row.update(ring_numbers(lines))
            row["empty"] = float(not lines.any())
            rows.append(row)
        out["thin"] = mean_sd(rows)
    return out


def main() -> None:
    path = cl.OUT / "policies.json"
    result = {"real": {}, "sets": {}}
    if path.exists():
        import json

        result = json.loads(path.read_text())
    if not result.get("real"):
        start = time.time()
        result["real"] = real_labels()
        cl.write_json(path, result)
        print(f"real labels measured in {time.time() - start:.0f} s", flush=True)
    for name in cl.set_names():
        if name in result["sets"]:
            continue
        start = time.time()
        result["sets"][name] = simulated(name)
        cl.write_json(path, result)
        print(f"{name} measured in {time.time() - start:.0f} s", flush=True)

    def cell(entry: dict, key: str, digits: int = 3) -> str:
        return f"{entry[key]['mean']:.{digits}f}" if key in entry else "-"

    print("\nMASK LABELS: fraction | skeleton mm/mm2 | width px (area/length) | local width median | share 1-2 / 3-4 / 5+ px | kept by 3x3 opening")
    def mask_row(title: str, e: dict) -> None:
        print(f"  {title:44s} {cell(e, 'fraction')} | {cell(e, 'skeleton_mm_per_mm2', 1)} | {cell(e, 'width_px', 2)} | {cell(e, 'local_width_median', 1)} | "
              f"{cell(e, 'share_1_2px', 2)} / {cell(e, 'share_3_4px', 2)} / {cell(e, 'share_5px_up', 2)} | {cell(e, 'opened3', 2)}")
    for kind, real in (("all", "giarratano all (train, 21 regions of 91 px)"), ("large", "octa500 large (train, 140 eyes)"), ("thick", "rose1_svc thick (train, 25)")):
        mask_row("REAL " + real, result["real"][real])
        for name, e in result["sets"].items():
            if kind in e and name.endswith("_svc"):
                mask_row(f"{name} {kind}", e[kind])
    print("\nLINE LABELS (superficial thin): fraction | mm/mm2 | off thick | on thick | share of pixels on thick | removed by thinning | thick or thin fraction")
    e, u = result["real"]["rose1_svc thin (train, 25)"], result["real"]["rose1_svc thick or thin (train, 25)"]
    print(f"  {'REAL rose1_svc thin (train, 25)':44s} {cell(e, 'fraction', 4)} | {cell(e, 'mm_per_mm2', 1)} | {cell(e, 'mm_per_mm2_off_thick', 1)} | {cell(e, 'mm_per_mm2_on_thick', 1)} | "
          f"{cell(e, 'share_of_pixels_on_thick', 2)} | {cell(e, 'removed_by_thinning', 3)} | {cell(u, 'fraction')} (gt = thick or thin in {u['equals_thick_or_thin']['mean']:.2f} of the images)")
    for name, s in result["sets"].items():
        if name.endswith("_svc"):
            e, u = s["thin"], s["thick or thin"]
            print(f"  {name:44s} {cell(e, 'fraction', 4)} | {cell(e, 'mm_per_mm2', 1)} | {cell(e, 'mm_per_mm2_off_thick', 1)} | {cell(e, 'mm_per_mm2_on_thick', 1)} | "
                  f"{cell(e, 'share_of_pixels_on_thick', 2)} | {cell(e, 'removed_by_thinning', 3)} | {cell(u, 'fraction')}")
    print("\nPIECES of the thin lines off the thick label (grown by one pixel): pieces per mm2 | median pixels of a piece | share of line pixels in pieces under 10 px | in the largest piece")
    def piece_row(title: str, e: dict) -> None:
        print(f"  {title:44s} {cell(e, 'off_thick_pieces_per_mm2', 1)} | {cell(e, 'off_thick_piece_pixels_median', 1)} | {cell(e, 'off_thick_share_of_pixels_in_pieces_under_10px', 2)} | "
              f"{cell(e, 'off_thick_share_of_pixels_in_largest_piece', 2)}   (whole thin label: {cell(e, 'pieces_per_mm2', 1)} pieces per mm2, largest piece {cell(e, 'share_of_pixels_in_largest_piece', 2)})")
    piece_row("REAL rose1_svc thin (train, 25)", result["real"]["rose1_svc thin (train, 25)"])
    for name, s in result["sets"].items():
        if name.endswith("_svc"):
            piece_row(name, s["thin"])
    print("\nDEEP RING: lines fraction | grown | mm/mm2 of picture | edge um (sd between pictures) | reach p50 / p90 / p95 um | mm/mm2 of ring | centre offset um | removed by thinning | empty")
    def ring_row(title: str, e: dict) -> None:
        edge = f"{e['edge_um']['mean']:.0f} ({e['edge_um']['sd']:.0f})" if "edge_um" in e else "-"
        print(f"  {title:44s} {cell(e, 'fraction', 4)} | {cell(e, 'grown_fraction')} | {cell(e, 'mm_per_mm2', 2)} | {edge} | {cell(e, 'reach_p50_um', 0)} / {cell(e, 'reach_p90_um', 0)} / "
              f"{cell(e, 'reach_p95_um', 0)} | {cell(e, 'mm_per_mm2_of_ring', 1)} | {cell(e, 'centre_offset_um', 0)} | {cell(e, 'removed_by_thinning', 3)} | {cell(e, 'empty', 2)}")
    ring_row("REAL rose1_dvc thin (train, 25)", result["real"]["rose1_dvc thin (train, 25)"])
    for name, s in result["sets"].items():
        if name.endswith("_dvc"):
            ring_row(name, s["thin"])


if __name__ == "__main__":
    main()
