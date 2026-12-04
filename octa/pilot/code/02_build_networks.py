"""Stage 2: the network of the 3 x 3 mm field at the fovea of one eye, by one capillary prototype.

    py.sh 02_build_networks.py NETWORK SEED [SEED ...]

NETWORK
  mesh, units, growth   the prototype as its own driver calls it, default parameters, its own margin
                        (mesh 0.4 mm, units 0.6 mm as its make_networks.py, growth 0.4 mm)
  meshnotwigs           ablation b: the mesh prototype on a node table without the twigs thinner than
                        12 um (the pruning of the engineer's run_variant.py, "twigs")
  trees                 ablation a: the drawn arterioles and venules alone, taken from the mesh network
                        of the eye (segments of role "tree") with their depths; needs mesh first

One process builds one network after the other; a network that is there is skipped. Written per eye
under work/networks/NETWORK/:
  e<seed>_nodes.parquet, e<seed>_segments.parquet, e<seed>.json    the interchange format
  e<seed>_bounds.npz    the layer boundaries of the eye on a grid of 10 um, from the layer model of the
                        prototype that made the network: x, y (mm) and nfl, gcl, ipl, inl, opl, rpe
                        (mm below the inner limiting membrane; outer border of each layer)
and work/records/net_NETWORK_<seed>.json (time, memory, counts).

No file of a prototype is changed. The eye comes from work/eyes (stage 1), handed over the way each
prototype's own loader would hand it: mesh and units get the state without its generator, growth with.
"""

from __future__ import annotations

import os
import pickle
import shutil
import sys
import time

import numpy as np
import pandas as pd

import common as c

UNITS_MARGIN = 0.6  # as make_networks.py of the units prototype
BOUNDS_STEP = 0.01  # mm
BOUNDS_REACH = 0.25  # mm beyond the field: more than either instrument reads


def load_eye(seed: int) -> tuple[dict, pd.DataFrame]:
    with open(c.EYES / f"eye{seed}.pkl", "rb") as handle:
        return pickle.load(handle)


def without_generator(state: dict) -> dict:
    return {k: v for k, v in state.items() if k != "rng"}


def prune_twigs(table: pd.DataFrame, thinner_than_um: float) -> tuple[pd.DataFrame, int]:
    """The node table as the engine would give it if it drew no twig thinner than the limit: ends of
    trees are taken away until none is thinner, and the rows are numbered anew (run_variant.py of the
    engineering trial, unchanged)."""
    attrs = dict(table.attrs)
    pruned = table.copy()
    while True:
        parent = pruned["parent"].to_numpy()
        has_child = np.isin(pruned.index.to_numpy(), parent[parent >= 0])
        thin_end = ~has_child & (parent >= 0) & (2000.0 * pruned["radius"].to_numpy() < thinner_than_um)
        if not thin_end.any():
            break
        pruned = pruned[~thin_end]
    number = dict(zip(pruned.index.to_numpy().tolist(), range(len(pruned))))
    pruned["parent"] = [number[p] if p >= 0 else -1 for p in pruned["parent"].to_numpy().tolist()]
    pruned.index = np.arange(len(pruned))
    pruned.attrs = attrs
    return pruned, len(table) - len(pruned)


def bounds_grid() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    half = c.SIDE_MM / 2 + BOUNDS_REACH
    count = int(round(2 * half / BOUNDS_STEP)) + 1
    xs = c.CENTRE[0] + np.linspace(-half, half, count)
    ys = c.CENTRE[1] + np.linspace(-half, half, count)
    gx, gy = np.meshgrid(xs, ys)
    return xs, ys, gx, gy


def save_bounds(prefix, xs: np.ndarray, ys: np.ndarray, bounds: dict[str, np.ndarray]) -> None:
    tmp = f"{prefix}_bounds.tmp.npz"
    np.savez_compressed(tmp, x=xs, y=ys, **{k: np.asarray(v, dtype=np.float32) for k, v in bounds.items()})
    os.replace(tmp, f"{prefix}_bounds.npz")


def describe(nodes: pd.DataFrame, segments: pd.DataFrame) -> dict:
    """Counts and lengths in the field proper, for the record."""
    import interchange as ix

    xa, ya = nodes["x"].reindex(segments["a"]).to_numpy(), nodes["y"].reindex(segments["a"]).to_numpy()
    xb, yb = nodes["x"].reindex(segments["b"]).to_numpy(), nodes["y"].reindex(segments["b"]).to_numpy()
    inside = (np.abs((xa + xb) / 2 - c.CENTRE[0]) <= c.SIDE_MM / 2) & (np.abs((ya + yb) / 2 - c.CENTRE[1]) <= c.SIDE_MM / 2)
    length = np.hypot(xa - xb, ya - yb)
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()
    diameter = 2000.0 * segments["radius"].to_numpy()
    per_area = lambda pick: float(length[inside & pick].sum() / c.SIDE_MM**2)  # noqa: E731
    return dict(
        nodes=int(len(nodes)),
        segments=int(len(segments)),
        segments_in_field=int(inside.sum()),
        projected_mm_per_mm2=dict(
            all=per_area(np.ones(len(kind), bool)),
            capillary=per_area(kind == ix.CAPILLARY),
            artery=per_area(kind == ix.ARTERY),
            vein=per_area(kind == ix.VEIN),
            lumen_20um_or_more=per_area(diameter >= 19.8),
            lumen_15um_or_more=per_area(diameter >= 15.0),
            lumen_12um_or_more=per_area(diameter >= 12.0),
            lumen_9um_or_more=per_area(diameter >= 9.0),
            **{f"bed{b}": per_area(bed == b) for b in sorted(set(bed.tolist()))},
        ),
        capillary_lumen_um_median=float(np.median(diameter[inside & (kind == ix.CAPILLARY)])) if (inside & (kind == ix.CAPILLARY)).any() else None,
    )


def build_mesh(seed: int, prefix, pruned: bool) -> dict:
    sys.path.insert(0, str(c.PROTO / "mesh"))
    import build
    import interchange as ix
    import layers as layer_model

    state, table = load_eye(seed)
    state = without_generator(state)
    extra = {}
    if pruned:
        table, removed = prune_twigs(table, c.TWIG_UM)
        extra = dict(node_table="without twigs thinner than %.0f um" % c.TWIG_UM, rows_removed=int(removed), rows_left=int(len(table)))
    nodes, segs, meta = build.make_network(seed, c.CENTRE, c.SIDE_MM, eye=(state, table))
    if pruned:
        meta["pilot"] = extra
    ix.save(prefix, nodes, segs, meta)
    xs, ys, gx, gy = bounds_grid()
    bounds = layer_model.Layers(seed, state["anat"]).boundaries(np.column_stack([gx.ravel(), gy.ravel()]))
    save_bounds(prefix, xs, ys, {k: bounds[k].reshape(gx.shape) for k in ("nfl", "gcl", "ipl", "inl", "opl")} | {"rpe": bounds["pr"].reshape(gx.shape)})
    return dict(margin=build.PARAMS["margin"], built_beyond_field_mm=build.PARAMS["margin"] + build.PARAMS["halo"], own_timing=meta.get("seconds"),
                flow=meta.get("flow"), **extra, **describe(nodes, segs))


def build_units(seed: int, prefix) -> dict:
    sys.path.insert(0, str(c.PROTO / "units"))
    import assemble as A
    import layers as L
    import plan

    state, table = load_eye(seed)
    state = without_generator(state)
    plan.grown = lambda s: (state, table)  # the eye of stage 1 instead of the prototype's own cache folder
    plan.eye_plan.cache_clear()
    res = A.make(seed, c.CENTRE, c.SIDE_MM, UNITS_MARGIN, prefix=prefix)
    xs, ys, gx, gy = bounds_grid()
    lay = L.layers(gx, gy, res["out"]["eye"])
    save_bounds(prefix, xs, ys, dict(nfl=lay["z_nfl_gcl"], gcl=lay["z_gcl_ipl"], ipl=lay["z_ipl_inl"], inl=lay["z_inl_opl"], opl=lay["z_opl_onl"], rpe=lay["z_rpe"]))
    own_layers = f"{prefix}_layers.npz"  # written by the prototype; the bounds file holds the same model on a finer grid
    if os.path.exists(own_layers):
        os.remove(own_layers)
    return dict(margin=UNITS_MARGIN, own_timing=res["meta"].get("seconds"), units=len(res["out"]["units"]), unsolved_units=len(res["meta"]["unsolved_units"]),
                **describe(res["nodes"], res["segments"]))


def build_growth(seed: int, prefix) -> dict:
    sys.path.insert(0, str(c.PROTO / "growth"))
    import beds
    import interchange as ix

    state, table = load_eye(seed)
    field = beds.Field(state, table, seed, c.CENTRE, c.SIDE_MM, verbose=False)
    nodes, segs, meta = field.build()
    ix.save(prefix, nodes, segs, meta)
    xs, ys, gx, gy = bounds_grid()
    b = field.layers.boundaries(gx.ravel(), gy.ravel())
    save_bounds(prefix, xs, ys, {k: np.asarray(b[k]).reshape(gx.shape) for k in ("nfl", "gcl", "ipl", "inl", "opl", "rpe")})
    return dict(margin=field.p["margin"], built_beyond_field_mm=field.pad, own_timing=meta.get("timing_s"), notes=meta.get("notes"), **describe(nodes, segs))


def build_trees(seed: int, prefix) -> dict:
    import interchange as ix

    source = c.network_prefix("mesh", seed)
    nodes, segs, meta = ix.load(source)
    tree_role = meta["roles"].index("tree")
    kept = segs[segs["role"] == tree_role].reset_index(drop=True)
    used = np.union1d(kept["a"].to_numpy(), kept["b"].to_numpy())
    nodes = nodes.loc[used]
    meta = dict(meta)
    meta["what"] = "ablation: the drawn arterioles and venules of the node table alone, with the depths of the design 'mesh'; no capillary, no connecting vessel"
    meta["pilot"] = dict(source=str(source), kept_role="tree", segments_of_source=int(len(segs)))
    ix.save(prefix, nodes, kept, meta)
    shutil.copyfile(f"{source}_bounds.npz", f"{prefix}_bounds.npz")
    return dict(margin=meta["field"]["margin"], **describe(nodes, kept))


def main() -> None:
    network, seeds = sys.argv[1], [int(s) for s in sys.argv[2:]]
    if network not in c.NETWORK_NAMES:
        raise SystemExit(f"unknown network {network!r}; known: {c.NETWORK_NAMES}")
    for seed in seeds:
        prefix = c.network_prefix(network, seed)
        record_path = c.RECORDS / f"net_{network}_{seed}.json"
        if record_path.exists() and os.path.exists(f"{prefix}_bounds.npz") and os.path.exists(f"{prefix}_segments.parquet"):
            continue
        prefix.parent.mkdir(parents=True, exist_ok=True)
        load0, wall0, cpu0 = os.getloadavg()[0], time.time(), c.cpu_s()
        if network == "mesh":
            record = build_mesh(seed, prefix, pruned=False)
        elif network == "meshnotwigs":
            record = build_mesh(seed, prefix, pruned=True)
        elif network == "units":
            record = build_units(seed, prefix)
        elif network == "growth":
            record = build_growth(seed, prefix)
        else:
            record = build_trees(seed, prefix)
        size = sum(os.path.getsize(f"{prefix}{suffix}") for suffix in ("_nodes.parquet", "_segments.parquet", ".json", "_bounds.npz"))
        record = dict(network=network, seed=seed, wall_s=round(time.time() - wall0, 1), cpu_s=round(c.cpu_s() - cpu0, 1), peak_mb=round(c.peak_mb()),
                      load_start=round(load0, 1), megabytes=round(size / 1e6, 1), **record)
        c.write_json(record_path, record)
        c.say(network, seed, {k: record[k] for k in ("wall_s", "cpu_s", "peak_mb", "segments", "segments_in_field", "megabytes", "load_start")})


if __name__ == "__main__":
    main()
