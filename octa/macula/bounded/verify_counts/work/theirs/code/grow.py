"""Grow ONE eye once and close its development under several variants.

    py.sh code/grow.py SEED VARIANT [VARIANT ...] [--snap] [--force]

Every variant of this experiment acts only in the closing of development (`plexus._finish`): none sets
`template_thin` or `fine_during`, which act while the eye develops. So the eye is developed ONCE with the default
parameters up to the moment `_finish` is entered; that state is copied, and each variant closes a copy of
it under its own parameters. The two entries of the state that `_init_state` makes from the stage's
parameters (`params`, `study_closing`) are made here as `_init_state` makes them. That this gives, leaf
for leaf, the state and the node table of `plexus.run(seed, variant)` is not assumed: `code/same_as_whole_run.py`
compares the digests written here with those of whole runs in fresh processes (`code/digest_eye.py`).

Kept per eye and variant:
    work/eyes/SEED__VARIANT.npz     the trees (par, flow, attached of both systems), what the stage reports
    work/nodes/SEED__VARIANT.pkl.gz the node table (geometry.vessel_nodes(state), with its attrs)
    work/digests/SEED__VARIANT__snap.json   digest of every leaf of state and node table, and the meta
    work/eyes/SEED__static.npz      sites, demand, neighbours, the planned zone (once per eye)
With --snap the state at the entry of `_finish` is kept (work/snap/SEED.pkl.gz) and used the next time.
"""
from __future__ import annotations

import copy
import gzip
import json
import pickle
import sys
import time
from typing import Any

import numpy as np

from common import VARIANTS, WORK, digest
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, plexus

assert "/verify_counts/eng/bounded/src/" in plexus.__file__, plexus.__file__  # the checker's copy of the same source


def _variant_file(name: str):  # noqa: ANN202
    """variants/NAME.json, or variants/trials/NAME.json for a trial on the development eyes."""
    path = VARIANTS / f"{name}.json"
    return path if path.exists() else VARIANTS / "trials" / f"{name}.json"


def developed(seed: int, keep: bool) -> tuple[dict[str, Any], float]:
    """The state of the eye of `seed`, default parameters, at the moment `_finish` is entered."""
    path = WORK / "snap" / f"{seed}.pkl.gz"
    if path.exists():
        with gzip.open(path, "rb") as handle:
            return pickle.load(handle), 0.0
    caught: dict[str, Any] = {}
    original = plexus._finish

    def catching(state: dict[str, Any]) -> None:
        caught["state"] = copy.deepcopy(state)
        raise StopIteration

    plexus._finish = catching
    start = time.process_time()
    try:
        plexus.run(seed, {})
    except StopIteration:
        pass
    finally:
        plexus._finish = original
    seconds = time.process_time() - start
    state = caught["state"]
    if keep:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with gzip.open(tmp, "wb", compresslevel=1) as handle:
            pickle.dump(state, handle, protocol=4)
        tmp.rename(path)
    return state, seconds


def closed(snapshot: dict[str, Any], params: dict[str, Any]) -> tuple[dict[str, Any], float]:
    """A copy of the developed state, closed under the parameters of a variant."""
    for name in params:
        assert name.startswith(("refine_", "fine_")) and name != "fine_during", name
    state = copy.deepcopy(snapshot)
    p = plexus.parameters(params)
    state["params"] = p
    # as plexus._init_state makes them
    from_fovea = np.hypot(state["pts"][:, 0], state["pts"][:, 1])
    lo, hi = p["fine_reach"]
    t = np.clip((from_fovea - lo) / (hi - lo), 0.0, 1.0)
    fine_gain = p["fine_gain"] * (1.0 - t * t * (3 - 2 * t)) if p["fine_gain"] > 0 else None
    state["study_closing"] = (
        dict(gain=fine_gain, foveal_log=None, region=from_fovea < hi)
        if p["refine_rounds"] > 0
        else None
    )
    assert state["study"] is None
    start = time.process_time()
    with np.errstate(all="ignore"):
        plexus._finish(state)
    state["done"] = True
    return state, time.process_time() - start


def main(seed: int, names: list[str], keep: bool, force: bool) -> None:
    for sub in ("eyes", "nodes", "digests"):
        (WORK / sub).mkdir(parents=True, exist_ok=True)
    names = [n for n in names if force or not (WORK / "digests" / f"{seed}__{n}__snap.json").exists()]
    if not names:
        print(seed, "nothing to do", flush=True)
        return
    snapshot, seconds_development = developed(seed, keep)
    static = WORK / "eyes" / f"{seed}__static.npz"
    if not static.exists():
        mesh, anat = snapshot["mesh"], snapshot["anat"]
        theta = np.linspace(0.0, 2 * np.pi, 361)
        np.savez_compressed(
            static,
            pts=snapshot["pts"],
            weight=mesh["weight"],
            nbr=mesh["nbr"],
            is_disc=mesh["is_disc"],
            disc=np.asarray(anat["disc"], float),
            disc_radius=np.float64(anat["disc_radius"]),
            zone_theta=theta,
            zone_radius=plexus._faz_outline(np.c_[np.cos(theta), np.sin(theta)], anat["faz"]),
            fixed_a=snapshot["trees"][ARTERY].fixed,
            fixed_v=snapshot["trees"][VEIN].fixed,
            root_a=np.int64(snapshot["trees"][ARTERY].root),
            root_v=np.int64(snapshot["trees"][VEIN].root),
            before_finish_par_a=snapshot["trees"][ARTERY].par,
            before_finish_par_v=snapshot["trees"][VEIN].par,
            before_finish_flow_a=snapshot["trees"][ARTERY].flow,
            before_finish_flow_v=snapshot["trees"][VEIN].flow,
        )
    for name in names:
        params = json.loads((_variant_file(name)).read_text())["plexus"]
        state, seconds_closing = closed(snapshot, params)
        start = time.process_time()
        nodes = geometry.vessel_nodes(state)
        seconds_geometry = time.process_time() - start
        trees = state["trees"]
        keep_arrays = {}
        for kind, letter in ((ARTERY, "a"), (VEIN, "v")):
            keep_arrays[f"par_{letter}"] = trees[kind].par
            keep_arrays[f"flow_{letter}"] = trees[kind].flow
            keep_arrays[f"attached_{letter}"] = trees[kind].attached
        tmp = WORK / "eyes" / f"{seed}__{name}.tmp.npz"
        np.savez_compressed(tmp, **keep_arrays)
        tmp.rename(WORK / "eyes" / f"{seed}__{name}.npz")
        tmp = WORK / "nodes" / f"{seed}__{name}.tmp"
        with gzip.open(tmp, "wb", compresslevel=1) as handle:
            pickle.dump(nodes, handle, protocol=4)
        tmp.rename(WORK / "nodes" / f"{seed}__{name}.pkl.gz")

        def per_system(key: str) -> dict[str, Any] | None:
            value = state.get(key)
            return None if value is None else {str(k): v for k, v in value.items()}

        meta = dict(
            seed=seed,
            variant=name,
            params=params,
            n_params=len(plexus.PARAMS),
            steps=int(state["step"]),
            time_days=float(state["time_days"]),
            sites=int(len(state["pts"])),
            nodes=int(len(nodes)),
            shared_edges_left=int(state["shared_edges_left"]),
            seconds_development=round(seconds_development, 2),
            seconds_closing=round(seconds_closing, 2),
            seconds_geometry=round(seconds_geometry, 2),
            refine_moved=per_system("refine_moved"),
            refine_taken_back=per_system("refine_taken_back"),
            refine_new_vessels_in_shared_edges=per_system("refine_new_vessels_in_shared_edges"),
            geometry_stats={k: (v if isinstance(v, (int, float, str, bool)) else str(v)) for k, v in (nodes.attrs.get("stats") or {}).items()},
        )
        result = dict(meta=meta, state=digest(state), nodes=digest(nodes))
        out = WORK / "digests" / f"{seed}__{name}__snap.json"
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=0, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))
        tmp.rename(out)
        moved = meta["refine_moved"]
        rounds = ""
        if moved:
            total = [a + v for a, v in zip(moved["1"], moved["2"])]
            last = max([i for i, m in enumerate(total) if m > 0], default=-1) + 1
            rounds = f", moved in round 1: {total[0]}, last round with a move: {last}"
            if meta["refine_taken_back"]:
                rounds += f", taken back: {sum(meta['refine_taken_back']['1']) + sum(meta['refine_taken_back']['2'])}"
        print(
            f"{seed} {name}: {meta['steps']} steps, {meta['nodes']} nodes, development {meta['seconds_development']} s, "
            f"closing {meta['seconds_closing']} s, geometry {meta['seconds_geometry']} s, shared left {meta['shared_edges_left']}{rounds}",
            flush=True,
        )


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(int(args[0]), args[1:], "--snap" in sys.argv, "--force" in sys.argv)
