"""The network of the 3 x 3 mm field at the fovea of one eye, by one capillary prototype, as its own
README and driver build it (default parameters, its own margin; common.DESIGNS).

    py.sh build_network.py DESIGN SEED [SEED ...]

One process serves one design (the four prototypes use the same module names). Nothing is written into
a prototype's folder: the folder is put on the import path, and the one place a prototype writes to by
itself, the cache of grown eyes (grow.CACHE, the same file in all four prototypes), is pointed to
work/eyes before anything is built, so each eye is grown once, on the pinned engine, and shared.

Writes work/networks/DESIGN/e<seed>_nodes.parquet, _segments.parquet, .json, _layers.npz (the exchange
format, as the prototype's assemble.make writes it) and work/records/net_DESIGN_<seed>.json: what is
needed to build the network again (design, seed, field, margin, the checksum of every file of the
prototype's folder that was imported) and a checksum of the tables, so that a network built again can
be shown to be the same. A network whose record and files exist is skipped.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np

import common as c


def content_hash(nodes, segments) -> str:
    """Checksum of what the renderer reads of a network (not of the parquet bytes)."""
    return c.sha256_arrays(
        nodes.index.to_numpy(),
        *(nodes[k].to_numpy(dtype=np.float64) for k in ("x", "y", "depth")),
        *(segments[k].to_numpy(dtype=np.int64) for k in ("a", "b", "kind", "bed")),
        segments["radius"].to_numpy(dtype=np.float64),
    )


def describe(nodes, segments) -> dict:
    """Lengths in the field proper, for the record (mm of projected length per mm^2)."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y = nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float)
    inside = (np.abs((x[a] + x[b]) / 2 - c.CENTRE[0]) <= c.SIDE_MM / 2) & (np.abs((y[a] + y[b]) / 2 - c.CENTRE[1]) <= c.SIDE_MM / 2)
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()
    lumen_um = 2000.0 * segments["radius"].to_numpy(dtype=float)
    per_area = lambda pick: float(length[inside & pick].sum() / c.SIDE_MM**2)  # noqa: E731
    return dict(
        nodes=int(len(nodes)),
        segments=int(len(segments)),
        segments_in_field=int(inside.sum()),
        projected_mm_per_mm2=dict(
            all=per_area(np.ones(len(kind), bool)),
            capillary=per_area(kind == 3),
            artery=per_area(kind == 1),
            vein=per_area(kind == 2),
            lumen_19p8um_or_more=per_area(lumen_um >= 19.8),
            lumen_15um_or_more=per_area(lumen_um >= 15.0),
            lumen_12um_or_more=per_area(lumen_um >= 12.0),
            lumen_9um_or_more_artery_or_vein=per_area((lumen_um >= 9.0) & (kind != 3)),
            **{f"bed{k}": per_area(bed == k) for k in sorted(set(bed.tolist()))},
        ),
        capillary_lumen_um_median=float(np.median(lumen_um[inside & (kind == 3)])) if (inside & (kind == 3)).any() else None,
    )


def main() -> None:
    design, seeds = sys.argv[1], [int(s) for s in sys.argv[2:]]
    if design not in c.DESIGNS:
        raise SystemExit(f"unknown design {design!r}; known: {', '.join(c.DESIGNS)}")
    spec = c.DESIGNS[design]
    proto = Path(spec["proto"])
    sys.path.insert(0, str(proto))
    import grow  # the prototype's; identical in all four

    c.EYES.mkdir(parents=True, exist_ok=True)
    grow.CACHE = c.EYES  # nothing is written beside the prototype
    import assemble as A  # the prototype's

    for seed in seeds:
        prefix = c.network_prefix(design, seed)
        record_path = c.RECORDS / f"net_{design}_{seed}.json"
        files = [Path(f"{prefix}{suffix}") for suffix in ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz")]
        if record_path.exists() and all(p.exists() for p in files):
            continue
        prefix.parent.mkdir(parents=True, exist_ok=True)
        eye_was_cached = (c.EYES / f"eye{seed}.pkl").exists()
        load0, wall0, cpu0 = os.getloadavg()[0], time.time(), c.cpu_s()
        res = A.make(seed, c.CENTRE, c.SIDE_MM, spec["margin"], prefix=prefix)
        wall = time.time() - wall0
        missing = [p.name for p in files if not p.exists()]
        if missing:
            raise SystemExit(f"{design} {seed}: the prototype did not write {missing}")
        nodes, segments, meta = res["nodes"], res["segments"], res["meta"]
        imported = sorted({Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, "__file__", None) and Path(m.__file__).resolve().parent == proto.resolve()})
        record = dict(
            design=design, seed=seed, centre=list(c.CENTRE), side_mm=c.SIDE_MM, margin_mm=spec["margin"], margin_from=spec["source"],
            call=f"assemble.make({seed}, {c.CENTRE}, {c.SIDE_MM}, {spec['margin']}, prefix=...)", prototype=str(proto),
            prototype_files_sha256={p.name: c.sha256_file(p) for p in imported},
            engine=str(c.ENGINE), eye_from_cache=eye_was_cached,
            content_sha256=content_hash(nodes, segments),
            wall_s=round(wall, 1), cpu_s=round(c.cpu_s() - cpu0, 1), peak_mb=round(c.peak_mb()), load_start=round(load0, 1),
            megabytes=round(sum(p.stat().st_size for p in files) / 1e6, 1),
            own_seconds=meta.get("seconds"), unsolved_units=len(meta.get("unsolved_units", []) or []),
            field_of_description=meta.get("field"),
            **describe(nodes, segments),
        )
        c.write_json(record_path, record)
        c.say("built", design, seed, {k: record[k] for k in ("wall_s", "cpu_s", "peak_mb", "segments", "segments_in_field", "megabytes", "load_start", "eye_from_cache")})


if __name__ == "__main__":
    main()
