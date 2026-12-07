"""Counts for the protocol of experiment 3D-1, made with the truth raster (truth/tubes.py)
and with the cells of the instrument. Simulated prototype networks only (read through
scene.legacy_network; flow not solved). Nothing real is read. No random draw, so no seed.

Usage: counts_by_the_raster.py EYE OUT_JSON

The definitions are those of the protocol, sections 3.1 to 3.5: the class of a draw is
"at least half lumen by volume, or a centre line passes"; arteries, veins, both together
and capillaries are each drawn by themselves; a scan could show a voxel when a cell that
overlaps its depths has signal and looks seen in one of the two volumes.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import ndimage

from vivarium_eye_vessels.octa import acquire, presets, randomise, scene

HERE = Path(__file__).resolve().parent
EXPERIMENT = HERE.parents[1]
sys.path.insert(0, str(EXPERIMENT / "truth"))
sys.path.insert(0, str(HERE.parent))
import depth_over_width as dow  # noqa: E402
import tubes as tb  # noqa: E402

NETWORKS = EXPERIMENT.parents[1] / "octa" / "round3" / "combined" / "networks"
SAMPLES, SAMPLE_UM, CELL_UM = 16, 12.5, 5.0
THICK_UM, LARGE_UM = 10.0, 15.0
SLOPES = ((0.0, 10.0), (10.0, 30.0), (30.0, 60.0), (60.0, 90.01))


def read_scene(eye: int) -> Any:
    prefix = str(NETWORKS / f"eye{eye}_3mm_fovea")
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    return scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS["angiovue_3mm"])


def of_class(grid: dict[str, np.ndarray]) -> np.ndarray:
    return (grid["lumen"] >= 0.5) | (grid["line"] >= 0)


def holder_row(grid: dict[str, np.ndarray]) -> np.ndarray:
    return np.where(grid["line"] >= 0, grid["line"], grid["piece"])


def shown_by_the_cells(made: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For every voxel of the experiment's grid: whether a cell that overlaps its depths
    is read in one of the two volumes (signal above 0 and looks seen above 0), whether
    such a cell has signal at all, and the largest signal of a read cell."""
    preset = made.preset
    quiet = randomise.Acquisition(motion=0.0)
    beam = acquire.beam_um(preset, quiet)
    scans = int(made.grid.a_scans)
    shown = np.zeros((SAMPLES, scans, scans), dtype=bool)
    signal = np.zeros((SAMPLES, scans, scans), dtype=bool)
    strongest = np.zeros((SAMPLES, scans, scans), dtype=np.float32)
    for volume in range(preset.volumes):
        sampled = acquire.cells_at_a_scans(made, beam, volume)
        blood_above = np.zeros((scans, scans))
        for n, k in enumerate(sampled.cells):
            with np.errstate(under="ignore"):
                under = sampled.lumen[n].astype(np.float64)
                seen = acquire.looks_seen(under, sampled.looks[n], blood_above, preset.looks_max)
                blood_above += under * sampled.looks[n]
            has = sampled.signal[n] > 0
            read = has & (seen > 0)
            top, bottom = CELL_UM * int(k), CELL_UM * int(k) + CELL_UM
            for s in range(SAMPLES):
                if top < SAMPLE_UM * (s + 1) and bottom > SAMPLE_UM * s:
                    shown[s] |= read
                    signal[s] |= has
                    np.maximum(strongest[s], np.where(read, sampled.signal[n], 0.0), out=strongest[s])
    return shown, signal, strongest


def under_another(thick: np.ndarray, kind: np.ndarray) -> np.ndarray:
    """Section 3.4: a thick voxel lies above in the A-scan and is not of the voxel's own
    run (thick voxels of one kind without a gap)."""
    above = np.zeros(thick.shape[1:], dtype=bool)
    base = np.zeros(thick.shape[1:], dtype=bool)
    under = np.zeros(thick.shape, dtype=bool)
    for s in range(thick.shape[0]):
        if s:
            same_run = thick[s] & thick[s - 1] & (kind[s] == kind[s - 1])
            base = np.where(same_run, base, above)
        under[s] = base
        above |= thick[s]
    return under


def runs(mask: np.ndarray) -> dict[str, Any]:
    labelled, count = ndimage.label(mask, structure=np.ones((3, 3, 3)))
    sizes = np.sort(np.bincount(labelled.ravel())[1:])[::-1]
    total = max(int(mask.sum()), 1)
    return {
        "voxels": int(mask.sum()),
        "runs": int(count),
        "runs_of_200_voxels_or_more": int((sizes >= 200).sum()),
        "share_of_the_largest_three": [round(float(v) / total, 4) for v in sizes[:3]],
        "voxels_in_runs_below_200": int(sizes[sizes < 200].sum()),
    }


def main(eye: int, out: str) -> None:
    started = time.time()
    made = read_scene(eye)
    grid = made.grid
    t, plane = tb.of_scene(made)
    calibre_of = 2.0 * t.radius_um

    def drawn(chosen: np.ndarray | None) -> dict[str, np.ndarray]:
        return tb.experiment_grid(tb.draw(t, plane, chosen), made)

    def tube_at(rows: np.ndarray) -> np.ndarray:
        return np.searchsorted(t.row, rows)

    full = drawn(None)
    wide = drawn(t.kind != 3)
    artery = drawn(t.kind == 1)
    vein = drawn(t.kind == 2)
    capillary = drawn(t.kind == 3)
    found: dict[str, Any] = {
        "script": "protocol/answer/counts_by_the_raster.py",
        "eye": eye,
        "network": f"eye{eye}_3mm_fovea (prototype, read through scene.legacy_network)",
        "preset": "angiovue_3mm",
        "seconds_truth": round(time.time() - started, 1),
    }

    # the classes ------------------------------------------------------------------------
    c_all, c_wide = of_class(full), of_class(wide)
    c_art, c_vein, c_cap_draw = of_class(artery), of_class(vein), of_class(capillary)
    c_cap = c_all & ~c_wide
    lumen = full["lumen"]
    found["voxels"] = int(lumen.size)
    found["by_share"] = {
        "any lumen": int((lumen > 0).sum()),
        "a tenth": int((lumen >= 0.1).sum()),
        "a quarter": int((lumen >= 0.25).sum()),
        "half": int((lumen >= 0.5).sum()),
        "half, or a centre line (chosen)": int(c_all.sum()),
    }
    found["class"] = {
        "all": int(c_all.sum()),
        "wide (class of the draw of arteries and veins)": int(c_wide.sum()),
        "capillary (class and not wide)": int(c_cap.sum()),
        "artery": int(c_art.sum()),
        "vein": int(c_vein.sum()),
        "artery and vein both": int((c_art & c_vein).sum()),
        "wide and neither artery nor vein": int((c_wide & ~c_art & ~c_vein).sum()),
        "capillary class without a class voxel of the capillary draw": int(
            (c_cap & ~c_cap_draw).sum()
        ),
        "class voxels of the capillary draw taken by wide": int((c_cap_draw & c_wide).sum()),
        "lumen_volume_share_in_class": round(float(lumen[c_all].sum() / lumen.sum()), 4),
    }

    # holders -----------------------------------------------------------------------------
    def calibre_in(grid_of: dict[str, np.ndarray]) -> np.ndarray:
        row = holder_row(grid_of)
        out = np.zeros(lumen.shape, dtype=np.float32)
        out[row >= 0] = calibre_of[tube_at(row[row >= 0])]
        return out

    cal_art, cal_vein = calibre_in(artery), calibre_in(vein)
    cap_row = holder_row(capillary)
    cal_cap = np.zeros(lumen.shape, dtype=np.float32)
    bed_cap = np.full(lumen.shape, -1, dtype=np.int8)
    cal_cap[c_cap] = calibre_of[tube_at(cap_row[c_cap])]
    bed_cap[c_cap] = t.bed[tube_at(cap_row[c_cap])]
    kind = np.zeros(lumen.shape, dtype=np.int8)
    kind[c_cap] = 3
    more_artery = artery["lumen"] >= vein["lumen"]
    kind[c_wide] = np.where(more_artery, 1, 2)[c_wide]
    kind[c_art & ~c_vein] = 1
    kind[c_vein & ~c_art] = 2
    # the holder of a wide class voxel is taken in the draw of its own kind (protocol, 3.2)
    cal_wide = np.where(kind == 1, cal_art, np.where(kind == 2, cal_vein, 0.0)).astype(np.float32)
    found["class"]["wide class voxels whose holder in the joint draw has another calibre"] = int(
        (c_wide & (np.abs(cal_wide - calibre_in(wide)) > 1e-6)).sum()
    )

    # A1: the centre lines by the share of their voxel -------------------------------------
    def lines(grid_of: dict[str, np.ndarray], which: np.ndarray | None = None) -> dict[str, Any]:
        on = grid_of["line"] >= 0
        if which is not None:
            on &= which
        n = max(int(on.sum()), 1)
        return {
            "centre_line_voxels": int(on.sum()),
            "half": round(float((lumen[on] >= 0.5).sum()) / n, 4),
            "a quarter": round(float((lumen[on] >= 0.25).sum()) / n, 4),
            "a tenth": round(float((lumen[on] >= 0.1).sum()) / n, 4),
            "chosen": round(float(c_all[on].sum()) / n, 4),
            "chosen, and in the capillary row": round(float(c_cap[on].sum()) / n, 4),
            "chosen, and in the wide row": round(float(c_wide[on].sum()) / n, 4),
        }

    line_bed = np.full(lumen.shape, -1, dtype=np.int8)
    on_cap = capillary["line"] >= 0
    line_bed[on_cap] = t.bed[tube_at(capillary["line"][on_cap])]
    found["centre_lines"] = {
        "capillaries": lines(capillary),
        **{f"capillaries of bed {b}": lines(capillary, line_bed == b) for b in range(5)},
        "arteries and veins": lines(wide),
    }

    # what the scan could show ---------------------------------------------------------------
    clock = time.time()
    shown, has_signal, strongest = shown_by_the_cells(made)
    found["seconds_cells"] = round(time.time() - clock, 1)

    def not_shown(mask: np.ndarray) -> dict[str, Any]:
        n = max(int(mask.sum()), 1)
        return {
            "voxels": int(mask.sum()),
            "not_shown": int((mask & ~shown).sum()),
            "share_not_shown": round(float((mask & ~shown).sum()) / n, 4),
            "of_them_no_signal_in_any_cell": int((mask & ~has_signal).sum()),
            "of_them_signal_but_no_looks_left": int((mask & ~shown & has_signal).sum()),
        }

    found["could_show"] = {
        "all": not_shown(c_all),
        "wide": not_shown(c_wide),
        "capillary": not_shown(c_cap),
        **{f"capillary, holder of bed {b}": not_shown(c_cap & (bed_cap == b)) for b in range(5)},
        "share_of_all_voxels_shown": round(float(shown.mean()), 4),
    }
    strong = strongest >= 0.5
    found["signal_of_half_free_flow_or_more"] = {
        "voxels": int(strong.sum()),
        "in_class": int((strong & c_all).sum()),
        "not_class_a_tenth_lumen_or_more": int((strong & ~c_all & (lumen >= 0.1)).sum()),
        "not_class_less_than_a_tenth": int((strong & ~c_all & (lumen > 0) & (lumen < 0.1)).sum()),
        "no_lumen_at_all": int((strong & (lumen == 0)).sum()),
        "class_voxels_shown_with_less_signal": int((c_all & shown & ~strong).sum()),
    }

    # U ------------------------------------------------------------------------------------
    positive = c_all & shown
    thick = (c_wide & (cal_wide >= THICK_UM)) | (c_cap & (cal_cap >= THICK_UM))
    under = under_another(thick, kind)
    found["under_another_vessel"] = {
        "thick_voxels": int(thick.sum()),
        "thick_voxels_held_by_capillaries": int((c_cap & (cal_cap >= THICK_UM)).sum()),
        "voxels_in_mask": int(under.sum()),
        "share_of_the_volume": round(float(under.mean()), 4),
        "class_voxels_in_mask": int((under & c_all).sum()),
        "of_them_shown": int((under & positive).sum()),
        "shown_wide": int((under & positive & c_wide).sum()),
        "shown_capillary": int((under & positive & c_cap).sum()),
    }

    # K ------------------------------------------------------------------------------------
    k_art = c_art & ~c_vein & (cal_art >= LARGE_UM)
    k_vein = c_vein & ~c_art & (cal_vein >= LARGE_UM)
    both = c_art & c_vein & (np.maximum(cal_art, cal_vein) >= LARGE_UM)
    px_art, px_vein = (k_art & shown).any(axis=0), (k_vein & shown).any(axis=0)
    large = ((c_wide & (cal_wide >= LARGE_UM)) & shown).any(axis=0)
    crossings = ndimage.label(px_art & px_vein, structure=np.ones((3, 3)))[1]
    found["k"] = {
        "artery_before_shown": runs(k_art),
        "vein_before_shown": runs(k_vein),
        "artery_shown": runs(k_art & shown),
        "vein_shown": runs(k_vein & shown),
        "voxels_of_both_kinds_left_out": int(both.sum()),
        "pixels_artery_only": int((px_art & ~px_vein).sum()),
        "pixels_vein_only": int((px_vein & ~px_art).sum()),
        "pixels_with_both": int((px_art & px_vein).sum()),
        "groups_of_pixels_with_both": int(crossings),
        "pixels_of_the_label_large": int(large.sum()),
    }

    # the 2D labels of 3.6 ------------------------------------------------------------------
    label_capillary = (positive & c_cap).any(axis=0) & ~large
    found["labels_2d"] = {
        "lumen": int(positive.any(axis=0).sum()),
        "large": int(large.sum()),
        "capillary": int(label_capillary.sum()),
        "pixels": int(large.size),
    }

    # the gates of R2, on the truth ----------------------------------------------------------
    below_ipl = full["layer"] >= 4
    below_opl = full["layer"] >= 6
    under_large = np.broadcast_to(large, lumen.shape)
    found["gates_on_the_truth"] = {
        "i_share_of_shown_class_voxels_under_the_label_large_below_IPL_INL": round(
            float((positive & under_large & below_ipl).sum())
            / max(int((positive & under_large).sum()), 1),
            4,
        ),
        "i_shown_class_voxels_under_the_label_large": int((positive & under_large).sum()),
        "i_share_of_wide_class_voxels_below_IPL_INL": round(
            float((c_wide & below_ipl).sum()) / max(int(c_wide.sum()), 1), 4
        ),
        "i_share_of_wide_class_voxels_of_15um_or_more_below_IPL_INL": round(
            float((c_wide & (cal_wide >= LARGE_UM) & below_ipl).sum())
            / max(int((c_wide & (cal_wide >= LARGE_UM)).sum()), 1),
            4,
        ),
        "share_of_the_volume_below_IPL_INL": round(float(below_ipl.mean()), 4),
        "ii_share_of_shown_class_voxels_below_OPL_ONL": round(
            float((positive & below_opl).sum()) / max(int(positive.sum()), 1), 6
        ),
        "share_of_the_volume_below_OPL_ONL": round(float(below_opl.mean()), 4),
        "iii_truth_the_scan_could_show": dow.depth_over_width(
            positive, large, float(grid.pitch_um)
        ),
        "iii_truth_whole": dow.depth_over_width(c_all, large, float(grid.pitch_um)),
    }

    # for the tube fields ---------------------------------------------------------------------
    x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
    found["surfaces_um_least_median_greatest"] = {}
    for name in [str(n) for n in full["surfaces"]]:
        depth = np.asarray(made.surfaces.boundary(name, x, y), dtype=np.float64)
        found["surfaces_um_least_median_greatest"][name] = [
            round(float(v), 1) for v in (depth.min(), np.median(depth), depth.max())
        ]
    length = tb.length_in_field_um(t, plane)
    in_plane = np.hypot(*(t.b_um[:, :2] - t.a_um[:, :2]).T)
    slope = np.degrees(np.arctan2(np.abs(t.b_um[:, 2] - t.a_um[:, 2]), in_plane))
    found["length_in_field_mm_by_slope"] = {}
    for name, group in (("capillaries", t.kind == 3), ("arteries and veins", t.kind != 3)):
        total = float(length[group].sum())
        found["length_in_field_mm_by_slope"][name] = {
            "mm": round(total / 1000.0, 2),
            **{
                f"{lo:g} to {min(hi, 90):g} degrees": round(
                    float(length[group & (slope >= lo) & (slope < hi)].sum()) / total, 4
                )
                for lo, hi in SLOPES
            },
        }
    found["seconds"] = round(time.time() - started, 1)
    json.dump(found, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2])
