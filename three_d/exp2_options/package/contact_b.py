"""Does the scratch volume maker of experiment 3D-1 read a network that the capillary
worktree grows? One contact: the field of contact_a.py (eye 2001, a development eye),
opened by the maker as it stands, one scan of the family ``random``, the truth of the
field by the scratch raster, the maker's checks C1 to C4. Numbers only: no array,
picture or label is written. The preset is the maker's (under a notice of its own:
numbers may be reported).

    PYTHONPATH=<exp1>/src_octa/src nice -n 15 /opt/vev/bin/python -B contact_b.py VOLUMES_DIR PREFIX OUT_JSON
"""

from __future__ import annotations

import json
import resource
import sys
import time

import numpy as np

MOST_MB = 1700.0


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def main(volumes_dir: str, prefix: str, out: str) -> None:
    sys.path.insert(0, volumes_dir)
    import pandas as pd
    import vivarium_eye_vessels
    from scipy import ndimage
    from vivarium_eye_vessels.octa import scene as scenes
    from vivarium_eye_vessels.octa import surfaces as layer_surfaces

    import volumes

    found: dict = {
        "instrument_file": vivarium_eye_vessels.__file__,
        "maker_file": volumes.__file__,
        "maker_digest": volumes.maker_digest(),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    def write() -> None:
        found["peak_mb_of_the_process"] = peak_mb()
        found["written_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(out, "w") as handle:
            json.dump(found, handle, indent=1, default=str)

    # Which door the network takes: the format's, or the adapter of old networks.
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    with open(prefix + ".json") as handle:
        meta = json.load(handle)
    with np.load(prefix + "_layers.npz") as layers:
        layer_grid = {name: layers[name] for name in layers.files}
    try:
        scenes.check_network(nodes, segments, meta)
        layer_surfaces.from_layer_grid(layer_grid)
        found["door"] = "check_network and from_layer_grid accept it: read as a network of the format"
    except (ValueError, KeyError) as error:
        found["door"] = f"refused by the format's door, so the old adapter is tried: {error!r}"[:900]
    del nodes, segments, meta, layer_grid
    write()

    clock = time.perf_counter()
    try:
        eye = volumes.open_eye(prefix, field=2001)
    except Exception as error:  # the contact is the question: say what stopped it
        found["open_eye"] = f"FAILED: {type(error).__name__}: {error}"[:1500]
        write()
        print(json.dumps(found, indent=1, default=str))
        return
    found["open_eye"] = "opened"
    found["seconds_open_eye"] = round(time.perf_counter() - clock, 2)
    found["peak_mb_after_open_eye"] = peak_mb()
    scene = eye.scene
    found["scene"] = {
        "legacy": bool(getattr(scene, "legacy", False)),
        "k_top": int(scene.grid.k_top),
        "k_bottom": int(scene.grid.k_bottom),
        "a_scans": int(scene.grid.a_scans),
        "counts": {k: (v if isinstance(v, (int, float, str)) else dict(v)) for k, v in dict(scene.counts).items()},
        "notes": [str(n)[:300] for n in getattr(scene, "notes", ())],
    }
    write()

    clock = time.perf_counter()
    try:
        made = volumes.scan(eye, "random", 0)
    except Exception as error:
        found["scan"] = f"FAILED: {type(error).__name__}: {error}"[:1500]
        write()
        print(json.dumps(found, indent=1, default=str))
        return
    found["seconds_first_scan"] = round(time.perf_counter() - clock, 2)
    found["peak_mb_after_scan"] = peak_mb()
    physics = {k: v for k, v in made.physics.items() if not isinstance(v, (dict, list))}
    found["scan"] = {
        "family": made.family,
        "field": made.field,
        "q": made.q,
        "physics": physics,
        "shape": list(made.volume.shape),
        "share_of_bytes_0": float((made.volume == 0).mean()),
        "share_with_tail_label": float(made.tail_label.mean()),
        "share_shown": float(made.shown.mean()),
        "counts": {k: (v if isinstance(v, (int, float, str, bool)) else str(v)[:300]) for k, v in made.counts.items()},
    }
    clock = time.perf_counter()
    second = volumes.scan(eye, "random", 1)
    found["seconds_a_further_scan"] = round(time.perf_counter() - clock, 2)
    del second
    write()
    if peak_mb() > MOST_MB:
        found["stopped"] = "memory above the bound of this script before the truth"
        write()
        return

    import joined

    clock = time.perf_counter()
    try:
        truth = joined.truth_of(eye)
    except Exception as error:
        found["truth"] = f"FAILED: {type(error).__name__}: {error}"[:1500]
        write()
        print(json.dumps(found, indent=1, default=str))
        return
    found["seconds_truth"] = round(time.perf_counter() - clock, 2)
    found["peak_mb_after_truth"] = peak_mb()
    klass, shown, k = truth["klass"], truth["shown"], truth["k"]
    structure = np.ones((3, 3, 3), dtype=bool)
    runs = {}
    for kind, name in ((1, "artery"), (2, "vein")):
        labels, count = ndimage.label(k == kind, structure=structure)
        sizes = np.bincount(labels.ravel())[1:] if count else np.zeros(0, dtype=int)
        runs[name] = {
            "voxels_of_K": int((k == kind).sum()),
            "runs": int(count),
            "runs_of_200_voxels_or_more": int((sizes >= 200).sum()),
            "share_of_the_largest_run": float(sizes.max() / max(sizes.sum(), 1)) if count else None,
            "voxels_in_runs_below_200": int(sizes[sizes < 200].sum()),
        }
    of_class = klass > 0
    samples_with_class = np.flatnonzero(of_class.any(axis=(1, 2)))
    found["truth"] = {
        "arrays": sorted(truth),
        "class_voxels": int(of_class.sum()),
        "class_voxels_by_klass": {str(n): int((klass == n).sum()) for n in (1, 2, 3)},
        "wide_class_voxels": int(((klass == 1) | (klass == 2)).sum()),
        "voxels_with_any_lumen": int((truth["lumen"] > 0).sum()),
        "class_voxels_the_scan_could_not_show": int((of_class & ~shown).sum()),
        "share_of_class_not_shown": float((of_class & ~shown).sum() / max(of_class.sum(), 1)),
        "voxels_of_both_kinds": int(truth["both"].sum()),
        "voxels_under_another_vessel": int(truth["under"].sum()),
        "class_voxels_under_another_vessel_shown": int((truth["under"] & of_class & shown).sum()),
        "deepest_sample_with_a_class_voxel": int(samples_with_class.max()),
        "first_sample_with_a_class_voxel": int(samples_with_class.min()),
        "K": runs,
        "label_lumen_share_of_a_scans": float(truth["label_lumen"].mean()),
        "label_large_share_of_a_scans": float(truth["label_large"].mean()),
        "label_capillary_share_of_a_scans": float(truth["label_capillary"].mean()),
        "layers_met": sorted(int(v) for v in np.unique(truth["layer"])),
        "thick_class_voxels_10um": int((of_class & (truth["calibre_um"] >= 10.0)).sum()),
    }
    write()
    if peak_mb() > MOST_MB:
        found["stopped"] = "memory above the bound of this script before the checks"
        write()
        return

    import checks

    clock = time.perf_counter()
    try:
        held = checks.run(made, klass)
        found["checks_random_q0"] = {
            "passes": held["passes"],
            "C1": {n: v for n, v in held["C1"].items() if not isinstance(v, (dict, list))},
            "C2": {n: v for n, v in held["C2"].items() if not isinstance(v, (dict, list))},
            "C3": {n: v for n, v in held["C3"].items() if not isinstance(v, (dict, list))},
            "C4": {n: v for n, v in held["C4"].items() if not isinstance(v, (dict, list))},
        }
    except Exception as error:
        found["checks_random_q0"] = f"FAILED: {type(error).__name__}: {error}"[:1500]
    found["seconds_checks"] = round(time.perf_counter() - clock, 2)
    write()
    print(json.dumps(found, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
