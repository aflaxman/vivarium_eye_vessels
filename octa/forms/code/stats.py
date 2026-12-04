"""The statistics of a picture: one code for a real picture and for the rendering of its layout.

    stats.measure(picture, um, device, whole)      -> {name: number}

Everything is the tested code of the continuity experiment (continuity/real/code/cont_measures.py: crests,
strands, line sets, runs and gaps, beading, floor, closed cells) and of the measuring judge
(design/judging_instrument/measure_code/measures.py: wide vessels and V, ridges, grain, widths). What this
module adds is the choice of the cut for the statistics that depend on the display: they are taken at EQUAL
LENGTH of visible line, at the cut c* (a share of the picture's white W) at which the line set is
`TARGET_MM` mm/mm2 long, found on cuts 0.05 W apart and then measured at c* itself, not read off a straight
line between two cuts (the verification's fault 8). test_stats.py tests that.

whole = False: a region of 91 x 91 px, measured whole (no ring, no wide vessels; the judge's ridges with V :=
the 99.5th percentile of the lightly smoothed region, as its `region_only`).
whole = True: a scan: the bed measures in the ring (0.5 to 1.4 mm from the centre of the avascular zone, wide
vessels and their margin left out: pictures.regions), the judge's measures on the valid picture.

Names (W: the picture's own white, its 99th percentile; V: the plateau of its wide vessels):
  W, V, V_over_W
  cut_15                  c*: the cut that leaves 15 mm/mm2 of line (how bright the lines are against white)
  length_0.3, length_0.4  length of the line set at 0.3 and 0.4 W (mm/mm2)
  ends_per_mm, run_median_um, run_weighted_um, gap_median_um, gaps_per_run, gap_depth, largest_piece, closed_share
                          at c*: free ends per mm of line; runs and gaps along strands; brightness of a gap
                          over the runs beside it; share of the length in the largest piece; share of the dark
                          ground in closed cells
  bead_cv, bead_r1        beading along strands (SD of the brightness less its running mean, over the mean) and
                          its correlation at one pixel
  ridge_over_W, ridge_p10_over_W, ridge_over_V, ridge_p10_over_V
                          the judge's ridges: median brightness and its dimmest tenth, over W and over V
  ridge_beading_cv, ridge_beading_r1, ridge_fwhm_um, ridge_mm
                          the judge's beading along a ridge, the width of ridges at half height, their length
  wide_grain_cv, wide_grain_r1, wide_fwhm_um, wide_edge_um
                          grain along the centre line of wide vessels, their width at half height, the rise of
                          their edge from 10 to 90 % (whole only; the edge was added after the planted runs: it
                          is the one statistic that the blur moves and the lumen of thin lines does not,
                          edge_check.py)
  floor_level, floor_grain, black_share
                          the floor between lines over W, its grain over W, the share of pixels at grey 0 or 1
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402

ms, rd = pc.ms, pc.rd
TARGET_MM = 15.0
COARSE_CUTS = tuple(np.round(np.arange(0.15, 0.7501, 0.05), 3))
NAMES = ("W", "V", "V_over_W", "cut_15", "length_0.3", "length_0.4", "ends_per_mm", "run_median_um", "run_weighted_um", "gap_median_um", "gaps_per_run", "gap_depth", "largest_piece", "closed_share",
         "bead_cv", "bead_r1", "ridge_over_W", "ridge_p10_over_W", "ridge_over_V", "ridge_p10_over_V", "ridge_beading_cv", "ridge_beading_r1", "ridge_fwhm_um", "ridge_mm",
         "wide_grain_cv", "wide_grain_r1", "wide_fwhm_um", "wide_edge_um", "floor_level", "floor_grain", "black_share")  # fmt: skip


def cut_for_length(c: dict, w: float, region: np.ndarray | None, um: float, units: np.ndarray, target_mm: float = TARGET_MM) -> tuple[float, dict]:
    """The cut (share of W) at which the line set is `target_mm` mm/mm2 long, and the lengths on the coarse cuts."""
    lengths = np.array([cm.line_set(c, cut * w, region, um, units=units)["length_mm_per_mm2"] for cut in COARSE_CUTS])
    return cm.crossing_down(np.array(COARSE_CUTS), lengths, target_mm), dict(zip(COARSE_CUTS, lengths.tolist()))


def bed_statistics(img: np.ndarray, um: float, region: np.ndarray | None, target_mm: float = TARGET_MM) -> dict:
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    full = np.ones(img.shape, dtype=bool) if region is None else region
    c = cm.crests(img, um, full, w)
    strand_list = cm.strands(c["crest"], c["brightness"])
    units = cm.strand_image(strand_list, img.shape)
    cut, lengths = cut_for_length(c, w, full, um, units, target_mm)
    out = {"W": w, "cut_15": float(cut), "length_0.3": lengths[0.3], "length_0.4": lengths[0.4]}
    if np.isfinite(cut):
        ls = cm.line_set(c, cut * w, full, um, units=units)
        raw = cm.runs_and_gaps(strand_list, c["brightness"], cut * w, um)
        rg = cm.summarise_runs(raw, ls["area_mm2"], um)
        out.update({"length_at_cut": ls["length_mm_per_mm2"], "ends_per_mm": ls.get("ends_per_mm"), "largest_piece": ls.get("largest_piece_share"), "run_median_um": rg.get("run_median_um"),
                    "run_weighted_um": rg.get("run_weighted_um"), "gap_median_um": rg.get("gap_median_um"), "gaps_per_run": rg.get("gaps_per_run"), "gap_depth": rg.get("gap_depth_median"),
                    "closed_share": cm.closed_cells(img >= cut * w, um)["share"]})  # fmt: skip
    bead = cm.beading(strand_list, c["brightness"], w)
    out.update({"bead_cv": bead.get("bead_cv"), "bead_r1": bead.get("bead_r1")})
    fl = cm.floor(img, full, w, um)
    out.update({"floor_level": fl["floor_level"], "floor_grain": fl["floor_grain"], "black_share": fl["black_share"]})
    return out


def measure(img: np.ndarray, um: float, device: str = "angiovue_3mm", whole: bool = False, target_mm: float = TARGET_MM) -> dict:
    img = np.asarray(img, dtype=float)
    if not whole:
        out = bed_statistics(img, um, None, target_mm)
        valid = np.ones(img.shape, dtype=bool)
        v = float(np.percentile(ndi.gaussian_filter(img, 0.7), 99.5))
        exclude = np.zeros(img.shape, dtype=bool)
        exclude[:4] = exclude[-4:] = True
        exclude[:, :4] = exclude[:, -4:] = True
        thin = ms.thin_vessel_measures(img, um, valid, v, exclude)
        wide_m: dict = {}
        plateau = None
    else:
        reg = pc.regions(img, um, device)
        out = bed_statistics(img, um, reg["ring"], target_mm)
        valid = reg["valid"]
        wide = ms.wide_vessels(img, um, valid)
        plateau = wide["V"] if wide is not None else None
        v = float(reg["V"])
        exclude = ~reg["bed"]
        thin = ms.thin_vessel_measures(img, um, valid, v, exclude)
        wide_m = ms.wide_vessel_measures(img, um, valid, wide) if wide is not None else {}
        out["zone_ok"] = bool(reg["zone_ok"])
    w = out["W"]
    out["V"] = plateau
    out["V_over_W"] = plateau / w if plateau else None
    grey = thin.get("ridge_brightness_grey")
    p10 = thin.get("ridge_brightness_p10_rel")
    out.update({
        "ridge_over_W": grey / w if grey is not None else None, "ridge_p10_over_W": p10 * v / w if p10 is not None else None,
        "ridge_over_V": grey / plateau if grey is not None and plateau else None, "ridge_p10_over_V": p10 * v / plateau if p10 is not None and plateau else None,
        "ridge_beading_cv": thin.get("ridge_beading_cv"), "ridge_beading_r1": thin.get("ridge_beading_r1"), "ridge_fwhm_um": thin.get("ridge_fwhm_um"), "ridge_mm": thin.get("ridge_mm_per_mm2"),
        "wide_grain_cv": wide_m.get("wide_grain_cv"), "wide_grain_r1": wide_m.get("wide_grain_r1"), "wide_fwhm_um": wide_m.get("wide_fwhm_um"), "wide_grain_pieces": wide_m.get("wide_grain_pieces"),
        "wide_edge_um": wide_m.get("wide_edge_10_90_um"),
    })  # fmt: skip
    return {k: (float(val) if isinstance(val, (int, float, np.floating, np.integer)) and not isinstance(val, bool) else val) for k, val in out.items()}


def summary(rows: list[dict], name: str) -> dict:
    """Median, mean and SD of a statistic over rows (pictures), leaving out what is missing."""
    values = np.array([r[name] for r in rows if r.get(name) is not None and np.isfinite(r[name])], dtype=float)
    if len(values) == 0:
        return {"n": 0, "median": float("nan"), "mean": float("nan"), "sd": float("nan")}
    return {"n": int(len(values)), "median": float(np.median(values)), "mean": float(values.mean()), "sd": float(values.std(ddof=1)) if len(values) > 1 else float("nan")}
