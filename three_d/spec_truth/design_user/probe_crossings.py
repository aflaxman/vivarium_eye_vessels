"""Third probe for the proposal: (1) can the two pieces of a listed crossing be found by
geometry, and do the depths of the saved pieces show the planned order; (2) in how many
voxels of the truth's hard label the instrument's cells hold no cover.

Simulated prototype networks (legacy adapter; arteries and veins by `kind`, since the
prototypes carry no role), preset plex_3mm (no notice). Usage: probe_crossings.py EYE OUT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from vivarium_eye_vessels.octa import presets, scene  # noqa: E402

import probe_file as pf  # noqa: E402

tb = pf.tb
NEAR_MM, AT_MM = 0.05, 0.005


def crossing_of(
    a0: np.ndarray, a1: np.ndarray, v0: np.ndarray, v1: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For every pair of an artery piece (rows of a0, a1) and a vein piece (v0, v1), in
    the plane: whether the two pieces cross, and where along each."""
    da, dv = a1 - a0, v1 - v0
    cross = da[:, None, 0] * dv[None, :, 1] - da[:, None, 1] * dv[None, :, 0]
    off = v0[None, :, :] - a0[:, None, :]
    with np.errstate(all="ignore"):
        t = (off[..., 0] * dv[None, :, 1] - off[..., 1] * dv[None, :, 0]) / cross
        u = (off[..., 0] * da[:, None, 1] - off[..., 1] * da[:, None, 0]) / cross
    meet = (cross != 0) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
    return meet, t, u


def main(eye: str, out: str) -> None:
    prefix = str(pf.NETWORKS / f"eye{eye}_3mm_fovea")
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    built = scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[pf.PRESET])
    result: dict[str, Any] = {"eye": eye, "preset": pf.PRESET}

    xy = nodes[["x", "y"]].to_numpy(dtype=float)
    depth_um = nodes["depth"].to_numpy(dtype=float) * 1000.0
    result["node_depth_um_range"] = [float(depth_um.min()), float(depth_um.max())]
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    radius_um = segments["radius"].to_numpy(dtype=float) * 1000.0
    kind = segments["kind"].to_numpy()
    middle = 0.5 * (xy[a] + xy[b])
    centre = np.asarray(meta["field"]["centre"], dtype=float)
    half = 0.5 * float(meta["field"]["side"])
    listed = meta["crossings"]
    rows = []
    for entry in listed:
        place = np.array([entry["x"], entry["y"]], dtype=float)
        if np.abs(place - centre).max() > half:
            continue
        near = np.abs(middle - place).max(axis=1) <= NEAR_MM
        arteries = np.flatnonzero(near & (kind == 1))
        veins = np.flatnonzero(near & (kind == 2))
        row: dict[str, Any] = {"artery_on_top": bool(entry["artery_on_top"]), "found": False}
        if len(arteries) and len(veins):
            meet, t, u = crossing_of(
                xy[a[arteries]], xy[b[arteries]], xy[a[veins]], xy[b[veins]]
            )
            pairs = np.argwhere(meet)
            best, best_far = None, AT_MM
            for i, j in pairs:
                at = xy[a[arteries[i]]] + t[i, j] * (xy[b[arteries[i]]] - xy[a[arteries[i]]])
                far = float(np.sqrt(((at - place) ** 2).sum()))
                if far <= best_far:
                    best, best_far = (i, j), far
            if best is not None:
                i, j = best
                ra, rv = int(arteries[i]), int(veins[j])
                za = depth_um[a[ra]] + t[i, j] * (depth_um[b[ra]] - depth_um[a[ra]])
                zv = depth_um[a[rv]] + u[i, j] * (depth_um[b[rv]] - depth_um[a[rv]])
                row.update(
                    found=True,
                    off_um=round(best_far * 1000.0, 3),
                    artery_depth_um=float(za),
                    vein_depth_um=float(zv),
                    gap_um=float(abs(za - zv) - radius_um[ra] - radius_um[rv]),
                    order_holds=bool((za < zv) == bool(entry["artery_on_top"])),
                    same_depth=bool(za == zv),
                    calibres_um=[float(2 * radius_um[ra]), float(2 * radius_um[rv])],
                )
        rows.append(row)
    found = [row for row in rows if row["found"]]
    result["crossings"] = {
        "listed": len(listed),
        "in_field": len(rows),
        "pair_found_by_geometry": len(found),
        "artery_on_top_planned": int(sum(row["artery_on_top"] for row in rows)),
        "order_holds": int(sum(row["order_holds"] for row in found)),
        "same_depth": int(sum(row["same_depth"] for row in found)),
        "lumens_meet_gap_below_0": int(sum(row["gap_um"] < 0 for row in found)),
        "gap_um_median": (
            float(np.median([row["gap_um"] for row in found])) if found else None
        ),
        "gap_um_least": float(min(row["gap_um"] for row in found)) if found else None,
        "off_um_largest": float(max(row["off_um"] for row in found)) if found else None,
        "calibre_um_least_of_a_pair": (
            float(min(min(row["calibres_um"]) for row in found)) if found else None
        ),
    }

    # the truth's hard label against the instrument's cells
    tubes, plane = tb.of_scene(built)
    truth = tb.draw(tubes, plane)
    made = tb.voxels(truth, pf.TOP_UM, pf.STEP_UM, pf.CELLS)
    lumen, line, bed = made["lumen"], made["line"], made["bed"]
    vessel = (lumen >= 0.5) | (line >= 0)
    grid = built.grid
    share = tb.a_scan_share(tb.en_face(built), built)
    cover = np.zeros(lumen.shape, dtype=np.float32)
    first = int(grid.k_top) - int(round(pf.TOP_UM / pf.STEP_UM))
    count = min(share.shape[0], pf.CELLS - first)
    cover[first : first + count] = share[:count]
    result["cells"] = {
        "vessel_voxels": int(vessel.sum()),
        "vessel_voxels_without_cover": int((vessel & (cover == 0)).sum()),
        "between_beds_vessel_voxels": int((vessel & (bed == 4)).sum()),
        "between_beds_without_cover": int((vessel & (bed == 4) & (cover == 0)).sum()),
        "cover_voxels": int((cover > 0).sum()),
        "cover_voxels_without_any_lumen": int(((cover > 0) & (lumen == 0)).sum()),
        "a_scans_any_lumen": int((lumen > 0).any(axis=0).sum()),
        "a_scans_any_cover": int((cover > 0).any(axis=0).sum()),
        "a_scans_both": int(((lumen > 0).any(axis=0) & (cover > 0).any(axis=0)).sum()),
    }
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
