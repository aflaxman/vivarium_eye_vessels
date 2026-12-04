"""What the real labels mark, measured with the loaders of the harness (read only): the numbers that
the label rules of the pilot rest on and that the fractions of the simulated sets are read against.

    EVAL_PY -I -B measure_real_labels.py OUT.json

EVAL_PY is the interpreter of the harness's environment. Nothing is written but OUT.json, which holds
numbers only (numbers measured on ROSE may be kept; no ROSE image or label is copied anywhere).

Measured
  octa500_3m   pixel fraction; length of the label's skeleton; width of the strokes along the skeleton
               (does it follow the vessel, or is it one width?)
  rose1_svc    fractions of gt, thick_gt, thin_gt; share of the thin lines that lie on thick vessels;
               length of the lines on and off thick vessels; width of the thick strokes
  rose1_dvc    how the traced lines lie about the avascular zone: radius of the innermost line in each
               direction and how far beyond it the lines reach; line length inside that ring
  giarratano   pixel fraction; skeleton length
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

EVAL_CODE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/code")
sys.path.insert(0, str(EVAL_CODE))
import datasets  # noqa: E402  (the harness's loaders; importing them writes nothing)

UM = 3000.0 / 304.0
SECTORS = 36


def line_length_px(lines: np.ndarray) -> float:
    """Length of one-pixel lines in pixels: steps between 8-neighbours, a diagonal step counted only
    where no straight step joins the same pixels (the estimator of the thin-volume prototype's labels)."""
    straight = (lines[:, 1:] & lines[:, :-1]).sum() + (lines[1:, :] & lines[:-1, :]).sum()
    diagonal = (lines[1:, 1:] & lines[:-1, :-1] & ~lines[1:, :-1] & ~lines[:-1, 1:]).sum() + (
        lines[1:, :-1] & lines[:-1, 1:] & ~lines[1:, 1:] & ~lines[:-1, :-1]
    ).sum()
    return float(straight + np.sqrt(2.0) * diagonal)


def per_area(length_px: float, pixels: int, um: float = UM) -> float:
    """mm of line per mm^2 of image."""
    return length_px / pixels / (um / 1000.0)


def stroke_widths(mask: np.ndarray) -> dict:
    """Width of the strokes of a mask along its skeleton, in pixels: twice the distance from a skeleton
    pixel to the background, less one (exact for strokes of odd width, one pixel low for even ones),
    and the area of the mask over the length of its skeleton."""
    skeleton = skeletonize(mask)
    distance = ndi.distance_transform_edt(mask)
    local = 2.0 * distance[skeleton] - 1.0
    length = line_length_px(skeleton)
    return dict(local=local, area_over_length=float(mask.sum() / max(length, 1e-9)), skeleton_length_px=length)


def quantiles(values: np.ndarray, at=(5, 10, 25, 50, 75, 90, 95)) -> dict:
    return {f"p{q}": float(np.percentile(values, q)) for q in at}


def summary(rows: list[dict], keys: list[str]) -> dict:
    return {k: dict(mean=float(np.mean([r[k] for r in rows])), sd=float(np.std([r[k] for r in rows])), min=float(np.min([r[k] for r in rows])),
                    max=float(np.max([r[k] for r in rows]))) for k in keys}


def octa500() -> dict:
    out = {}
    for part in ("train", "test"):
        rows, pooled = [], []
        for s in datasets.load("octa500_3m", part):
            w = stroke_widths(s.target)
            pooled.append(w["local"])
            # does a stroke follow the vessel? grey value of the image under the skeleton against the local width
            skeleton = skeletonize(s.target)
            grey = ndi.gaussian_filter(s.image, 1.0)[skeleton]
            local = w["local"]
            rows.append(dict(
                fraction=float(s.target.mean()),
                skeleton_mm_per_mm2=per_area(w["skeleton_length_px"], s.target.size),
                width_area_over_length_px=w["area_over_length"],
                width_p10=float(np.percentile(local, 10)), width_p50=float(np.percentile(local, 50)), width_p90=float(np.percentile(local, 90)),
                share_width_5px_or_more=float((local >= 5).mean()),
                corr_width_grey=float(np.corrcoef(local, grey)[0, 1]) if local.std() > 0 else 0.0,
            ))
        pooled = np.concatenate(pooled)
        out[part] = dict(n=len(rows), **summary(rows, list(rows[0])), local_width_px_pooled=quantiles(pooled),
                         local_width_px_histogram={str(int(v)): float((np.round(pooled) == v).mean()) for v in range(1, 12)})
    return out


def rose_svc() -> dict:
    out = {}
    for part in ("train", "val", "test"):
        rows, pooled = [], []
        folder = datasets.paths.ROSE1 / "SVC" / ("test" if part == "test" else "train")
        for s in datasets.load("rose1_svc", part):
            sid = s.sid.split("_")[-1]
            thick = datasets._mask(folder / "thick_gt" / f"{sid}.tif")
            thin = s.centre
            valid = s.valid
            w = stroke_widths(thick)
            pooled.append(w["local"])
            n = int(valid.sum())
            yy, xx = np.indices(thin.shape)
            radius = np.hypot(yy - (thin.shape[0] - 1) / 2, xx - (thin.shape[1] - 1) / 2)
            off = thin & ~thick
            rows.append(dict(
                fraction_gt=float(s.target[valid].mean()),
                fraction_thick=float(thick[valid].mean()),
                fraction_thin=float(thin[valid].mean()),
                fraction_thin_off_thick=float(off[valid].mean()),
                share_of_thin_on_thick=float((thin & thick).sum() / max(thin.sum(), 1)),
                thin_mm_per_mm2=per_area(line_length_px(thin), thin.size),
                thin_off_thick_mm_per_mm2=per_area(line_length_px(off), thin.size),
                thin_on_thick_mm_per_mm2=per_area(line_length_px(thin & thick), thin.size),
                thick_skeleton_mm_per_mm2=per_area(w["skeleton_length_px"], thick.size),
                thick_width_area_over_length_px=w["area_over_length"],
                thick_width_p10=float(np.percentile(w["local"], 10)), thick_width_p50=float(np.percentile(w["local"], 50)),
                thick_width_p90=float(np.percentile(w["local"], 90)),
                # are the traced capillaries spread over the field or gathered at the fovea? line pixels off thick vessels per pixel, by radius
                thin_off_density_r_under_0p5mm=float(off[(radius * UM < 500) & valid].mean()),
                thin_off_density_r_0p5_to_1mm=float(off[(radius * UM >= 500) & (radius * UM < 1000) & valid].mean()),
                thin_off_density_r_over_1mm=float(off[(radius * UM >= 1000) & valid].mean()),
                unused_pixels=float(1.0 - n / thin.size),
            ))
        pooled = np.concatenate(pooled)
        out[part] = dict(n=len(rows), **summary(rows, list(rows[0])), thick_local_width_px_pooled=quantiles(pooled),
                         thick_local_width_px_histogram={str(int(v)): float((np.round(pooled) == v).mean()) for v in range(1, 12)})
    return out


def ring_of(lines: np.ndarray) -> dict | None:
    """Geometry of traced lines about the zone they surround. Centre: the centroid of the convex hull of
    the lines. Per direction (36 sectors): radius of the innermost and of the outermost line pixel."""
    from skimage.morphology import convex_hull_image

    if lines.sum() < 20:
        return None
    hull = convex_hull_image(lines)
    cy, cx = ndi.center_of_mass(hull)
    ys, xs = np.nonzero(lines)
    r = np.hypot(ys - cy, xs - cx) * UM
    sector = (np.floor((np.arctan2(-(ys - cy), xs - cx) % (2 * np.pi)) / (2 * np.pi) * SECTORS).astype(int)) % SECTORS
    inner = np.full(SECTORS, np.nan)
    outer = np.full(SECTORS, np.nan)
    for k in range(SECTORS):
        if (sector == k).any():
            inner[k], outer[k] = r[sector == k].min(), r[sector == k].max()
    have = np.isfinite(inner)
    if have.sum() < SECTORS // 2:
        return None
    # the inner edge, smoothed over three sectors, as the border of the zone in each direction
    filled = np.where(have, inner, np.nanmedian(inner))
    edge = ndi.uniform_filter1d(filled, 3, mode="wrap")
    beyond = r - edge[sector]
    return dict(centre=(float(cy), float(cx)), inner=inner, outer=outer, beyond=beyond, radius=r, sectors_with_lines=int(have.sum()),
                hull_fraction=float(hull.mean()))


def rose_dvc() -> dict:
    out = {}
    for part in ("train", "val", "test"):
        rows, beyond_all, radius_all, centre_offsets = [], [], [], []
        for s in datasets.load("rose1_dvc", part):
            lines = s.centre
            ring = ring_of(lines)
            row = dict(
                fraction_lines=float(lines[s.valid].mean()),
                fraction_grown=float(s.target[s.valid].mean()),
                lines_mm_per_mm2_of_image=per_area(line_length_px(lines), lines.size),
                line_pixels=float(lines.sum()),
            )
            if ring is not None:
                inner, outer, beyond = ring["inner"], ring["outer"], ring["beyond"]
                row.update(
                    inner_radius_um_median=float(np.nanmedian(inner)),
                    outer_radius_um_median=float(np.nanmedian(outer)),
                    ring_depth_um_median=float(np.nanmedian(outer - inner)),
                    beyond_edge_um_p50=float(np.percentile(beyond, 50)), beyond_edge_um_p75=float(np.percentile(beyond, 75)),
                    beyond_edge_um_p90=float(np.percentile(beyond, 90)), beyond_edge_um_p95=float(np.percentile(beyond, 95)),
                    sectors_with_lines=float(ring["sectors_with_lines"]),
                    hull_fraction=ring["hull_fraction"],
                    centre_offset_um=float(np.hypot(ring["centre"][0] - (lines.shape[0] - 1) / 2, ring["centre"][1] - (lines.shape[1] - 1) / 2) * UM),
                )
                # line length per area of the ring between the inner edge and the 90th percentile of reach
                reach = np.percentile(beyond, 90)
                area_mm2 = np.pi * ((np.nanmedian(inner) + reach) ** 2 - np.nanmedian(inner) ** 2) / 1e6
                row["lines_mm_per_mm2_of_ring"] = float(line_length_px(lines) * UM / 1000.0 * 0.9 / max(area_mm2, 1e-9))
                beyond_all.append(beyond)
                radius_all.append(ring["radius"])
            rows.append(row)
        keys = [k for k in rows[0] if all(k in r for r in rows)]
        entry = dict(n=len(rows), n_with_ring=len(beyond_all), **summary(rows, keys))
        if beyond_all:
            entry["beyond_edge_um_pooled"] = quantiles(np.concatenate(beyond_all), at=(5, 25, 50, 75, 90, 95, 99))
            entry["radius_from_ring_centre_um_pooled"] = quantiles(np.concatenate(radius_all), at=(5, 25, 50, 75, 90, 95, 99))
        out[part] = entry
    return out


def giarratano() -> dict:
    out = {}
    for part in ("train", "val", "test"):
        rows = []
        for s in datasets.load("giarratano", part):
            skeleton = skeletonize(s.target)
            w = stroke_widths(s.target)
            rows.append(dict(fraction=float(s.target.mean()), skeleton_pixels_per_pixel=float(skeleton.mean()),
                             skeleton_mm_per_mm2=per_area(line_length_px(skeleton), skeleton.size), width_area_over_length_px=w["area_over_length"],
                             width_p50=float(np.percentile(w["local"], 50))))
        out[part] = dict(n=len(rows), **summary(rows, list(rows[0])))
    return out


def main() -> None:
    result = dict(
        note="numbers only; measured with the harness's loaders; pixel 9.868 um; ROSE numbers: Ma et al. 2021",
        octa500_3m=octa500(),
        rose1_svc=rose_svc(),
        rose1_dvc=rose_dvc(),
        giarratano=giarratano(),
    )
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")

    def show(name: str, entry: dict, keys: list[str]) -> None:
        for part, e in entry.items():
            print(f"{name} {part} (n={e['n']}): " + "; ".join(f"{k} {e[k]['mean']:.4g} (sd {e[k]['sd']:.3g})" for k in keys if k in e))

    show("octa500_3m", result["octa500_3m"], ["fraction", "skeleton_mm_per_mm2", "width_area_over_length_px", "width_p10", "width_p50", "width_p90",
                                              "share_width_5px_or_more", "corr_width_grey"])
    for part, e in result["octa500_3m"].items():
        print("   local width pooled", part, e["local_width_px_pooled"], "histogram", {k: round(v, 3) for k, v in e["local_width_px_histogram"].items()})
    show("rose1_svc", result["rose1_svc"], ["fraction_gt", "fraction_thick", "fraction_thin", "fraction_thin_off_thick", "share_of_thin_on_thick",
                                            "thin_mm_per_mm2", "thin_off_thick_mm_per_mm2", "thin_on_thick_mm_per_mm2", "thick_skeleton_mm_per_mm2",
                                            "thick_width_area_over_length_px", "thick_width_p10", "thick_width_p50", "thick_width_p90",
                                            "thin_off_density_r_under_0p5mm", "thin_off_density_r_0p5_to_1mm", "thin_off_density_r_over_1mm"])
    for part, e in result["rose1_svc"].items():
        print("   thick local width pooled", part, e["thick_local_width_px_pooled"], "histogram", {k: round(v, 3) for k, v in e["thick_local_width_px_histogram"].items()})
    show("rose1_dvc", result["rose1_dvc"], ["fraction_lines", "fraction_grown", "lines_mm_per_mm2_of_image", "line_pixels", "inner_radius_um_median",
                                            "outer_radius_um_median", "ring_depth_um_median", "beyond_edge_um_p50", "beyond_edge_um_p75", "beyond_edge_um_p90",
                                            "beyond_edge_um_p95", "lines_mm_per_mm2_of_ring", "centre_offset_um", "sectors_with_lines"])
    for part, e in result["rose1_dvc"].items():
        print("   beyond the inner edge, pooled", part, e.get("beyond_edge_um_pooled"), "radius", e.get("radius_from_ring_centre_um_pooled"))
    show("giarratano", result["giarratano"], ["fraction", "skeleton_pixels_per_pixel", "skeleton_mm_per_mm2", "width_area_over_length_px", "width_p50"])


if __name__ == "__main__":
    main()
