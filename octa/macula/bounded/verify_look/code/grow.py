"""Grow ONE eye under each variant by a WHOLE RUN of the engine's public interface (no copy-and-close):

    py.sh code/grow.py SEED [VARIANT ...] [--octa U,Bs]

    state = plexus.run(seed, variant parameters); nodes = network.vessel_network(state, seed)

Kept per eye and variant:
    work/nodes/SEED__V.pkl.gz     the node table with its attrs
    work/trees/SEED__V.npz        par, flow, attached of both systems
    work/trees/SEED__static.npz   sites, demand, the planned zone outline, disc (once per eye, from U)
    work/digests/SEED__V.json     digest of every leaf of state and node table (the check's digest), meta
    work/octa/eyes/V/eyeSEED.pkl  with --octa: (state without its generator, nodes), as the bed generator reads it
"""
from __future__ import annotations

import gzip
import json
import pickle
import sys
import time

import numpy as np

from common import ORDER, WORK, digest, variant
from vivarium_eye_vessels.retina import ARTERY, VEIN, network, plexus

assert "/bounded/verify_look/src/" in plexus.__file__, plexus.__file__


def main(seed: int, names: list[str], octa: list[str]) -> None:
    for sub in ("nodes", "trees", "digests"):
        (WORK / sub).mkdir(parents=True, exist_ok=True)
    for name in names:
        out = WORK / "digests" / f"{seed}__{name}.json"
        want_octa = name in octa and not (WORK / "octa" / "eyes" / name / f"eye{seed}.pkl").exists()
        if out.exists() and not want_octa:
            continue
        params = variant(name)
        start = time.process_time()
        with np.errstate(all="ignore"):
            state = plexus.run(seed, params)
        seconds_run = time.process_time() - start
        start = time.process_time()
        nodes = network.vessel_network(state, seed)
        seconds_geometry = time.process_time() - start
        trees = state["trees"]
        arrays = {}
        for kind, letter in ((ARTERY, "a"), (VEIN, "v")):
            arrays[f"par_{letter}"] = trees[kind].par
            arrays[f"flow_{letter}"] = trees[kind].flow
            arrays[f"attached_{letter}"] = trees[kind].attached
            arrays[f"root_{letter}"] = np.int64(trees[kind].root)
        np.savez_compressed(WORK / "trees" / f"{seed}__{name}.tmp.npz", **arrays)
        (WORK / "trees" / f"{seed}__{name}.tmp.npz").rename(WORK / "trees" / f"{seed}__{name}.npz")
        if name == "U":
            theta = np.linspace(0.0, 2 * np.pi, 721)
            anat = state["anat"]
            np.savez_compressed(
                WORK / "trees" / f"{seed}__static.npz",
                pts=state["pts"],
                demand=np.asarray(state["mesh"]["weight"], float),
                zone_theta=theta,
                zone_radius=plexus._faz_outline(np.c_[np.cos(theta), np.sin(theta)], anat["faz"]),
                disc=np.asarray(anat["disc"], float),
                disc_radius=np.float64(anat["disc_radius"]),
                fovea=np.asarray(anat["fovea"], float),
                caliber=np.float64(anat["eye"]["caliber"]),
                vein_to_artery=np.float64(anat["eye"]["vein_to_artery"]),
            )
        tmp = WORK / "nodes" / f"{seed}__{name}.tmp"
        with gzip.open(tmp, "wb", compresslevel=1) as handle:
            pickle.dump(nodes, handle, protocol=4)
        tmp.rename(WORK / "nodes" / f"{seed}__{name}.pkl.gz")
        if name in octa:
            folder = WORK / "octa" / "eyes" / name
            folder.mkdir(parents=True, exist_ok=True)
            kept = dict(state)
            kept.pop("rng", None)
            with open(folder / f"eye{seed}.pkl", "wb") as handle:
                pickle.dump((kept, nodes), handle)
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
            seconds_run=round(seconds_run, 2),
            seconds_geometry=round(seconds_geometry, 2),
        )
        result = dict(meta=meta, state=digest(state), nodes=digest(nodes))
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=0, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))
        tmp.rename(out)
        print(f"{seed} {name}: {meta['steps']} steps, {meta['nodes']} nodes, run {meta['seconds_run']} s, geometry {meta['seconds_geometry']} s, shared left {meta['shared_edges_left']}", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    octa = []
    for i, a in enumerate(sys.argv):
        if a == "--octa":
            octa = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
    main(int(args[0]), args[1:] or ORDER, octa)
