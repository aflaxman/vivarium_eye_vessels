"""One field of one eye of the capillary worktree, grown once, with its seconds, its memory
and what a volume maker would ask of it. Eye 2001 (a development eye of the port's own
documents and of the scouts); 3 mm at the fovea, flow not solved. Numbers only.

    PYTHONPATH=<wt/port_base>/src nice -n 15 /opt/vev/bin/python -B contact_a.py OUT_PREFIX OUT_JSON
"""

from __future__ import annotations

import json
import resource
import sys
import time

import numpy as np

import vivarium_eye_vessels
from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus

SEED = 2001


def peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def main(prefix: str, out: str) -> None:
    found: dict = {
        "package_file": vivarium_eye_vessels.__file__,
        "seed": SEED,
        "field": "3 mm at (0, 0), flow=False, default parameters",
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    clock = time.perf_counter()
    state = plexus.run(SEED)
    found["seconds_growth"] = round(time.perf_counter() - clock, 2)
    found["peak_mb_after_growth"] = round(peak_mb(), 1)
    clock = time.perf_counter()
    table = network.vessel_network(state, SEED)
    found["seconds_node_table"] = round(time.perf_counter() - clock, 2)
    found["node_table_rows"] = int(len(table))
    clock = time.perf_counter()
    nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
    found["seconds_plan_and_network"] = round(time.perf_counter() - clock, 2)
    found["peak_mb_after_network"] = round(peak_mb(), 1)
    clock = time.perf_counter()
    interchange.save(prefix, nodes, segments, meta, layer_grid)
    found["seconds_save"] = round(time.perf_counter() - clock, 2)

    kind = segments["kind"].to_numpy()
    radius_um = 1000.0 * segments["radius"].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    place = nodes[["x", "y", "depth"]].to_numpy()
    index = {node: row for row, node in enumerate(nodes.index.to_numpy())}
    rows_a = np.array([index[n] for n in a])
    rows_b = np.array([index[n] for n in b])
    pa, pb = place[rows_a], place[rows_b]
    length_um = 1000.0 * np.linalg.norm(pb - pa, axis=1)
    plane_um = 1000.0 * np.linalg.norm((pb - pa)[:, :2], axis=1)
    depth_um = 1000.0 * 0.5 * (pa[:, 2] + pb[:, 2])
    top_um = 1000.0 * np.minimum(pa[:, 2], pb[:, 2]) - radius_um
    bottom_um = 1000.0 * np.maximum(pa[:, 2], pb[:, 2]) + radius_um
    middle = 0.5 * (pa[:, :2] + pb[:, :2])
    in_field = (np.abs(middle[:, 0]) <= 1.5) & (np.abs(middle[:, 1]) <= 1.5)

    found["nodes"] = int(len(nodes))
    found["pieces"] = int(len(segments))
    found["pieces_by_kind"] = {str(k): int((kind == k).sum()) for k in (1, 2, 3)}
    found["pieces_by_role"] = {
        interchange.ROLES[int(r)]: int(n)
        for r, n in zip(*np.unique(segments["role"].to_numpy(), return_counts=True))
    }
    found["pieces_by_bed"] = {
        str(int(r)): int(n)
        for r, n in zip(*np.unique(segments["bed"].to_numpy(), return_counts=True))
    }
    found["pieces_with_middle_in_the_field"] = int(in_field.sum())
    for name, chosen in (
        ("all", in_field),
        ("capillary", in_field & (kind == 3)),
        ("artery_or_vein", in_field & (kind != 3)),
    ):
        total = float(length_um[chosen].sum())
        found[f"in_field_{name}"] = {
            "pieces": int(chosen.sum()),
            "length_mm": round(total / 1000.0, 2),
            "length_mm_per_mm2": round(total / 1000.0 / 9.0, 2),
            "share_of_length_with_middle_below_200um": float(
                length_um[chosen & (depth_um > 200.0)].sum() / max(total, 1e-12)
            ),
            "share_of_length_with_middle_above_0um": float(
                length_um[chosen & (depth_um < 0.0)].sum() / max(total, 1e-12)
            ),
            "share_of_length_with_lumen_bottom_below_200um": float(
                length_um[chosen & (bottom_um > 200.0)].sum() / max(total, 1e-12)
            ),
            "deepest_lumen_bottom_um": round(float(bottom_um[chosen].max()), 2),
            "highest_lumen_top_um": round(float(top_um[chosen].min()), 2),
            "calibre_um_percentiles_5_50_95": [
                round(float(v), 2) for v in np.percentile(2.0 * radius_um[chosen], [5, 50, 95])
            ],
            "calibre_um_max": round(float(2.0 * radius_um[chosen].max()), 2),
        }
    wide = in_field & (kind != 3)
    for cut in (10.0, 15.0, 25.0):
        chosen = wide & (2.0 * radius_um >= cut)
        found[f"artery_or_vein_of_{cut:g}um_or_more_length_mm"] = {
            "artery": round(float(length_um[chosen & (kind == 1)].sum()) / 1000.0, 2),
            "vein": round(float(length_um[chosen & (kind == 2)].sum()) / 1000.0, 2),
        }
    found["pieces_longer_than_15um_in_space"] = int((length_um > 15.0).sum())
    found["pieces_longer_than_12p5um_in_the_plane"] = int((plane_um > 12.5).sum())
    found["longest_piece_um"] = round(float(length_um.max()), 2)
    found["shortest_piece_um"] = float(length_um.min())
    found["layer_grid_arrays"] = sorted(layer_grid)
    z_ilm = np.asarray(layer_grid["z_ilm"], dtype=float)
    found["z_ilm_min_max_mm"] = [float(z_ilm.min()), float(z_ilm.max())]
    for name in ("z_nfl_gcl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe", "z_bm"):
        z = 1000.0 * np.asarray(layer_grid[name], dtype=float)
        found[f"{name}_um_min_median_max"] = [
            round(float(v), 1) for v in (z.min(), np.median(z), z.max())
        ]
    found["description_keys"] = sorted(meta)
    found["description_flow"] = {
        key: meta["flow"][key] for key in ("solved", "note") if key in meta.get("flow", {})
    }
    found["description_field"] = meta.get("field")
    found["description_format_version"] = meta.get("format_version")
    found["crossings_listed"] = len(meta.get("crossings", []))
    found["speed_all_nan"] = bool(np.isnan(segments["speed"].to_numpy()).all())
    found["peak_mb_of_the_process"] = round(peak_mb(), 1)
    found["ended_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(out, "w") as handle:
        json.dump(found, handle, indent=1, default=str)
    print(json.dumps(found, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
