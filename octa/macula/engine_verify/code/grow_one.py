"""Grow ONE eye in a fresh process and write what the verification needs.

    pyp.sh code/grow_one.py EYE pin_base     the pinned engine: digest of the state and of the node table
    pyv.sh code/grow_one.py EYE base         the patched copy, every new parameter at its default: digest, and
                                             kept for measuring: trees, the trees as _finish finds them, node table
    pyv.sh code/grow_one.py EYE best         the patched copy with the best variant: the same, with the trees as
                                             they are when the closing stage begins and when it ends
    pyv.sh code/grow_one.py EYE best_plain   the best variant, nothing instrumented: digest only

Files: work/digests/EYE__MODE.json, work/eyes/EYE__MODE.npz, work/nodes/EYE__MODE.pkl. An existing digest is
not made again (a cut queue goes on where it stopped).
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

from common import EYES, WORK, best_variant, digest
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, plexus


def main(eye: str, mode: str) -> None:
    out = WORK / "digests" / f"{eye}__{mode}.json"
    if out.exists():
        print("exists", out)
        return
    for sub in ("digests", "eyes", "nodes"):
        (WORK / sub).mkdir(parents=True, exist_ok=True)
    source = plexus.__file__
    if mode == "pin_base":
        assert "/wt/engine_pin/src/" in source, source
        assert len(plexus.PARAMS) == 124, len(plexus.PARAMS)
    else:
        assert "/engine_verify/src/" in source, source
        assert len(plexus.PARAMS) == 137, len(plexus.PARAMS)
    seed, params = EYES[eye]
    params = dict(params)
    if mode.startswith("best"):
        params.update(best_variant())

    snap: dict[str, dict] = {}
    if mode in ("base", "best"):
        original = plexus._refine

        def watched(state: dict) -> bool:
            trees = state["trees"]
            snap["begin"] = {
                kind: dict(par=t.par.copy(), flow=t.flow.copy()) for kind, t in trees.items()
            }
            snap["begin"]["shared"] = int(len(plexus.shared_sites(trees, state["params"])))
            ran = original(state)
            snap["end"] = {
                kind: dict(par=t.par.copy(), flow=t.flow.copy()) for kind, t in trees.items()
            }
            snap["end"]["shared"] = int(len(plexus.shared_sites(trees, state["params"])))
            snap["ran"] = bool(ran)
            return ran

        plexus._refine = watched

    t0 = time.process_time()
    state = plexus.run(seed, params)
    t1 = time.process_time()
    nodes = geometry.vessel_nodes(state)
    t2 = time.process_time()

    trees = state["trees"]
    meta = dict(
        eye=eye,
        mode=mode,
        seed=seed,
        params=params,
        source=source,
        n_params=len(plexus.PARAMS),
        hashseed=os.environ.get("PYTHONHASHSEED", ""),
        seconds_growth=round(t1 - t0, 2),
        seconds_geometry=round(t2 - t1, 2),
        steps=int(state["step"]),
        time_days=float(state["time_days"]),
        done=bool(state["done"]),
        sites=int(len(state["pts"])),
        nodes=int(len(nodes)),
        shared_edges_left=int(state["shared_edges_left"]),
        refine_moved={str(k): v for k, v in state.get("refine_moved", {}).items()},
        stage_ran=snap.get("ran"),
        shared_at_stage_begin=snap.get("begin", {}).get("shared"),
        shared_at_stage_end=snap.get("end", {}).get("shared"),
    )
    result = dict(meta=meta, state=digest(state), nodes=digest(nodes))

    if mode in ("base", "best"):
        mesh = state["mesh"]
        keep = dict(
            pts=state["pts"],
            weight=mesh["weight"],
            nbr=mesh["nbr"],
            is_disc=mesh["is_disc"],
            vascular=state["vascular"],
            disc=np.asarray(state["anat"]["disc"], float),
            disc_radius=np.float64(state["anat"]["disc_radius"]),
        )
        for kind, name in ((ARTERY, "a"), (VEIN, "v")):
            tree = trees[kind]
            keep[f"par_{name}"] = tree.par
            keep[f"flow_{name}"] = tree.flow
            keep[f"attached_{name}"] = tree.attached
            keep[f"fixed_{name}"] = tree.fixed
            keep[f"root_{name}"] = np.int64(tree.root)
            for moment in ("begin", "end"):
                if moment in snap:
                    keep[f"{moment}_par_{name}"] = snap[moment][kind]["par"]
                    keep[f"{moment}_flow_{name}"] = snap[moment][kind]["flow"]
        tmp = WORK / "eyes" / f"{eye}__{mode}.tmp.npz"
        np.savez_compressed(tmp, **keep)
        tmp.rename(WORK / "eyes" / f"{eye}__{mode}.npz")
        tmp = WORK / "nodes" / f"{eye}__{mode}.tmp.pkl"
        nodes.to_pickle(tmp)
        tmp.rename(WORK / "nodes" / f"{eye}__{mode}.pkl")

    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=0, default=lambda v: v.tolist()))
    tmp.rename(out)
    print(
        f"{eye} {mode}: {meta['sites']} sites, {meta['steps']} steps, {meta['nodes']} nodes, "
        f"growth {meta['seconds_growth']} s, geometry {meta['seconds_geometry']} s, "
        f"shared left {meta['shared_edges_left']}",
        flush=True,
    )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
