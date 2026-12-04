"""Grow ONE eye once with the patched copy of the engine and close its development under the trees of several roots.

    octa/macula/bounded/build/py.sh code/tt_eyes.py SEED ROOT [ROOT ...]        ROOT: U S Bs checkU U2 farU farS farBs

The bounded stage's own functions do the work, imported from where they lie and unchanged (bounded/build/code/grow.py:
`developed`, the eye at its default parameters up to the moment the closing of development is entered, and `closed`,
a copy of that state closed under the parameters of a variant file; that this gives the state of a whole run leaf for
leaf is that stage's result, checked twice: bounded/build/work/identity_final.txt, verify_counts, verify_look). Only
its work folder is another: nothing is written into the bounded stage's folder.

Written per root:
    work/eyes/ROOT/eye<SEED>.pkl      (state without its generator, network.vessel_network(state, SEED)): the form in
                                      which the bed generator's grow.py reads an eye from its cache
    work/digests/<SEED>__<ROOT>.json  a digest of every leaf of the state and of geometry.vessel_nodes(state) (the
                                      bounded stage's `digest`), the parameters, seconds, and a few counts of the trees
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tt_paths as tp  # noqa: E402

sys.path.insert(0, str(tp.BOUNDED / "code"))
import common as bc  # noqa: E402  (the bounded stage's: paths, digest)

assert Path(bc.__file__).resolve().parent == (tp.BOUNDED / "code").resolve(), bc.__file__
bc.WORK = tp.WORK / "bounded_work"  # grow.py takes its work folder from here at import; keep=False writes nothing there
import grow  # noqa: E402  (asserts that the engine on the path is bounded/build/src)

assert grow.WORK == tp.WORK / "bounded_work"

import numpy as np  # noqa: E402
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, network, plexus  # noqa: E402


def tree_counts(nodes) -> dict:  # noqa: ANN001
    """A few plain counts of the drawn vessels within the 3 mm field at the fovea, for the log (no measure of the study)."""
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(int)
    has = parent >= 0
    xm, ym = np.where(has, 0.5 * (x + x[np.maximum(parent, 0)]), x), np.where(has, 0.5 * (y + y[np.maximum(parent, 0)]), y)
    length = np.where(has, np.hypot(x - x[np.maximum(parent, 0)], y - y[np.maximum(parent, 0)]), 0.0)
    inside = has & (np.abs(xm) <= 1.5) & (np.abs(ym) <= 1.5)
    lumen = 2000.0 * nodes["radius"].to_numpy(float)
    out = {"rows": int(len(nodes)), "rows_in_field": int(inside.sum()), "mm_per_mm2_in_field": float(length[inside].sum() / 9.0)}
    for cut in (9.0, 15.0, 18.2, 19.8, 30.0):
        out[f"mm_per_mm2_in_field_lumen_{cut:g}um_or_more"] = float(length[inside & (lumen >= cut)].sum() / 9.0)
    r_mid = np.hypot(xm, ym)
    out["widest_lumen_within_0.6mm_um"] = float(lumen[has & (r_mid <= 0.6)].max()) if (has & (r_mid <= 0.6)).any() else None
    return out


def main(seed: int, roots: list[str]) -> None:
    (tp.WORK / "digests").mkdir(parents=True, exist_ok=True)
    t0 = time.process_time()
    w0 = time.time()
    snapshot, _ = grow.developed(seed, False)
    seconds_development = time.process_time() - t0
    for root in roots:
        variant = tp.VARIANT_OF[root]
        params = json.loads((tp.BOUNDED / "variants" / f"{variant}.json").read_text())["plexus"]
        t1 = time.process_time()
        state, seconds_closing = grow.closed(snapshot, params)
        nodes = network.vessel_network(state, seed)
        table = geometry.vessel_nodes(state)
        seconds = time.process_time() - t1
        record = dict(
            seed=seed, root=root, variant=variant, params=params, engine=plexus.__file__, n_params=len(plexus.PARAMS),
            variant_file_sha256=__import__("hashlib").sha256((tp.BOUNDED / "variants" / f"{variant}.json").read_bytes()).hexdigest(),
            steps=int(state["step"]), time_days=float(state["time_days"]), sites=int(len(state["pts"])), shared_edges_left=int(state["shared_edges_left"]),
            refine_rounds=int(state["params"]["refine_rounds"]), refine_bound=int(state["params"]["refine_bound"]), refine_slack=float(state["params"]["refine_slack"]),
            attached={"artery": int(state["trees"][ARTERY].attached.sum()), "vein": int(state["trees"][VEIN].attached.sum())},
            seconds_development_cpu=round(seconds_development, 2), seconds_closing_cpu=round(seconds_closing, 2), seconds_closing_and_tables_cpu=round(seconds, 2),
            trees=tree_counts(nodes), state=bc.digest(state), nodes=bc.digest(table),
        )
        out = tp.WORK / "eyes" / root
        out.mkdir(parents=True, exist_ok=True)
        kept = dict(state)
        kept.pop("rng", None)
        tmp = out / f"eye{seed}.tmp"
        with open(tmp, "wb") as handle:
            pickle.dump((kept, nodes), handle)
        tmp.rename(out / f"eye{seed}.pkl")
        path = tp.WORK / "digests" / f"{seed}__{root}.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(record, indent=0, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))
        tmp.rename(path)
        t = record["trees"]
        print(f"{time.strftime('%H:%M:%S', time.gmtime())} eye {seed} {root} ({variant}): {record['steps']} steps, {t['rows']} rows, in the field {t['mm_per_mm2_in_field']:.2f} mm/mm2 "
              f"({t['mm_per_mm2_in_field_lumen_18.2um_or_more']:.2f} of 18.2 um and more); closing {seconds_closing:.1f} s, with tables {seconds:.1f} s", flush=True)
    print(f"{time.strftime('%H:%M:%S', time.gmtime())} eye {seed}: development {seconds_development:.1f} s CPU, everything {time.process_time() - t0:.1f} s CPU, {time.time() - w0:.1f} s wall", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:])
