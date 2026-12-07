"""The package's rule for the truth in depth (the worktree of the truth volume) on the
field of contact_a.py: its standard volume, with seconds and memory, and the same rule on
the grid of experiment 3D-1 (16 samples of 12.5 um, 304 A-scans) held against the truth
of the scratch raster (contact_c1.py). Numbers only.

    PYTHONPATH=<wt/truth_volume>/src nice -n 15 /opt/vev/bin/python -B contact_c2.py PREFIX SCRATCH_NPZ OUT_JSON
"""

from __future__ import annotations

import json
import resource
import sys
import time

import numpy as np
import pandas as pd


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def main(prefix: str, scratch: str, out: str) -> None:
    import vivarium_eye_vessels
    from vivarium_eye_vessels.octa import truth, tubes
    from vivarium_eye_vessels.retina import interchange

    found: dict = {
        "package_file": vivarium_eye_vessels.__file__,
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    with open(prefix + ".json") as handle:
        meta = json.load(handle)
    with np.load(prefix + "_layers.npz") as layers:
        layer_grid = {name: layers[name] for name in layers.files}

    try:
        interchange.validate(nodes, segments, meta, layer_grid)
        found["this_trees_format_takes_the_ports_network"] = True
    except Exception as error:
        found["this_trees_format_takes_the_ports_network"] = (
            f"refused: {type(error).__name__}: {error}"[:700]
        )

    for a_scans in (300, 304):
        clock, work = time.perf_counter(), time.process_time()
        try:
            arrays = truth.volume(nodes, segments, meta, layer_grid, (0.0, 0.0), 3.0, a_scans)
        except Exception as error:
            found[f"truth_volume_{a_scans}"] = f"FAILED: {type(error).__name__}: {error}"[:1500]
            continue
        seconds, of_work = time.perf_counter() - clock, time.process_time() - work
        lumen, vessel = arrays["lumen"], arrays["vessel"]
        planes = np.flatnonzero((lumen > 0).any(axis=(1, 2)))
        found[f"truth_volume_{a_scans}"] = {
            "seconds_by_the_clock": round(seconds, 2),
            "seconds_of_work": round(of_work, 2),
            "peak_mb_after": peak_mb(),
            "shape": list(lumen.shape),
            "first_cell": int(arrays["first_cell"][0]),
            "lines": int(arrays["lines"][0]),
            "megabytes_of_the_arrays": round(
                sum(a.nbytes for a in arrays.values()) / 1e6, 1
            ),
            "voxels_lumen": int((lumen > 0).sum()),
            "voxels_vessel": int(vessel.sum()),
            "voxels_centreline": int((arrays["centreline"] >= 0).sum()),
            "first_and_last_plane_with_lumen": [int(planes.min()), int(planes.max())],
            "depth_um_of_those_planes": [
                5.0 * (int(arrays["first_cell"][0]) + int(planes.min())),
                5.0 * (int(arrays["first_cell"][0]) + int(planes.max()) + 1),
            ],
            "voxels_by_kind_of_the_holder": {
                str(k): int((arrays["kind"] == k).sum()) for k in (1, 2, 3)
            },
            "voxels_two_kinds": int(
                np.isin(arrays["kinds"], (3, 5, 6, 7)).sum()
            ),
        }
        if a_scans == 300:
            try:
                clock = time.perf_counter()
                truth.check(arrays, segments)
                found["truth_check_300"] = f"passes in {time.perf_counter() - clock:.2f} s"
            except Exception as error:
                found["truth_check_300"] = f"FAILED: {type(error).__name__}: {error}"[:700]
        del arrays, lumen, vessel

    # The same rule on the grid of experiment 3D-1.
    pieces, plane = truth.tubes_of(nodes, segments, (0.0, 0.0), 3.0, 304)
    clock = time.perf_counter()
    made = tubes.shares(pieces, plane, 0.0, 12.5, 16)
    found["seconds_shares_on_16_samples_of_12p5um"] = round(time.perf_counter() - clock, 2)
    units = plane.lines * plane.lines * int(round(12.5 * plane.steps_per_um))
    lumen12 = made["lumen"].astype(np.float64) / units
    class12 = (made["lumen"] >= units // 2) | (made["centreline"] >= 0)
    with np.load(scratch) as held:
        klass, share = held["klass"], held["lumen"].astype(np.float64)
    theirs = klass > 0
    both = int((class12 & theirs).sum())
    found["against_the_scratch_raster_of_3D_1"] = {
        "grid": [16, 304, 304],
        "units_of_a_voxel": int(units),
        "class_voxels_package_rule": int(class12.sum()),
        "class_voxels_scratch_raster": int(theirs.sum()),
        "in_both": both,
        "only_package_rule": int((class12 & ~theirs).sum()),
        "only_scratch_raster": int((~class12 & theirs).sum()),
        "dice": 2.0 * both / max(int(class12.sum()) + int(theirs.sum()), 1),
        "largest_difference_of_the_lumen_share": float(np.abs(lumen12 - share).max()),
        "root_mean_square_difference_of_the_share_where_either_has_lumen": float(
            np.sqrt(np.mean((lumen12 - share)[(lumen12 > 0) | (share > 0)] ** 2))
        ),
        "voxels_where_the_share_differs_by_more_than_0p001": int(
            (np.abs(lumen12 - share) > 1e-3).sum()
        ),
        "sum_of_shares_package_over_scratch": float(lumen12.sum() / share.sum()),
        "half_lumen_voxels_package": int((made["lumen"] >= units // 2).sum()),
        "half_lumen_voxels_scratch": int((share >= 0.5).sum()),
        "centre_line_voxels_package": int((made["centreline"] >= 0).sum()),
    }
    found["peak_mb_of_the_process"] = peak_mb()
    found["ended_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(out, "w") as handle:
        json.dump(found, handle, indent=1, default=str)
    print(json.dumps(found, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
