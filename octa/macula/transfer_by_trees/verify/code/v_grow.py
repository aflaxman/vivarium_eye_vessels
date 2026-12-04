"""The checker's own growing of ONE eye under ONE variant, as a WHOLE RUN in a fresh process.

    octa/macula/bounded/build/py.sh  -B verify/code/v_grow.py SEED U|S|Bs patched     (the patched copy, bounded/build/src)
    octa/macula/bounded/build/pyp.sh -B verify/code/v_grow.py SEED U pinned           (the pinned engine, wt/engine_pin/src)
    ... SEED U patched null                                                           (the eye goes to verify/work/null; no large pickle)
    ... SEED U patched null2 SEED+1000                                                (the eye of SEED lies in the cache of verify/work/null2 under another number)

The builder develops an eye once and closes it three times (the bounded stage's grow.developed / grow.closed). Here
nothing of that is used: plexus.run(seed, parameters of the variant file) from the first step to the last, one process
per eye and variant. Written:

    verify/work/rebuild/work/eyes/ROOT/eye<SEED>.pkl      (state without its generator, network.vessel_network(state, SEED)):
                                                          the form in which the bed generator's grow.py reads an eye
                                                          (patched only; ROOT is the variant's name)
    verify/work/grown/<SEED>__<VARIANT>__<ENGINE>.pkl     (state without generator, node table of geometry.vessel_nodes)
                                                          for a leaf-by-leaf comparison by v_compare_eyes.py
    verify/work/grown/<SEED>__<VARIANT>__<ENGINE>.json    the bounded stage's digest of state and table (the form of the
                                                          builder's work/digests/<SEED>__<ROOT>.json), seconds, counts
"""
from __future__ import annotations

import importlib.util
import json
import pickle
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
VERIFY = SCRATCH / "octa/macula/transfer_by_trees/verify"
BOUNDED = SCRATCH / "octa/macula/bounded/build"


def bounded_digest():  # the bounded stage's digest function, loaded from its file without putting its folder on the path
    spec = importlib.util.spec_from_file_location("bounded_common", BOUNDED / "code" / "common.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.digest


def main() -> None:
    seed, variant, engine = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    base = sys.argv[4] if len(sys.argv) > 4 else "rebuild"  # "rebuild" or "null": where the eye in the cache form goes
    save_as = int(sys.argv[5]) if len(sys.argv) > 5 else seed  # the number under which the eye lies in the cache: another number makes the bed generator draw another bed on these trees
    from vivarium_eye_vessels.retina import geometry, network, plexus

    where = {"patched": "/bounded/build/src/", "pinned": "/wt/engine_pin/src/"}[engine]
    assert where in plexus.__file__ and where in geometry.__file__ and where in network.__file__, (plexus.__file__, geometry.__file__)
    spec = json.loads((BOUNDED / "variants" / f"{variant}.json").read_text())
    assert not spec.get("geometry"), spec
    params = dict(spec["plexus"])
    if engine == "pinned":
        assert params == {}, "the pinned engine has no option of the stage"
    t0, w0 = time.process_time(), time.time()
    state = plexus.run(seed, params)  # the whole run
    seconds_run = time.process_time() - t0
    assert state["done"] and int(state["seed"]) == seed if "seed" in state else state["done"]
    nodes = network.vessel_network(state, seed)
    table = geometry.vessel_nodes(state)
    digest = bounded_digest()
    kept = dict(state)
    kept.pop("rng", None)
    out = VERIFY / "work" / "grown"
    out.mkdir(parents=True, exist_ok=True)
    name = f"{seed}__{variant}__{engine}"
    if base == "rebuild":  # kept for the leaf-by-leaf comparison with the pinned engine (12 MB)
        with open(out / f"{name}.pkl", "wb") as handle:
            pickle.dump((kept, table), handle)
    if engine == "patched":
        cache = VERIFY / "work" / base / "work" / "eyes" / variant
        cache.mkdir(parents=True, exist_ok=True)
        tmp = cache / f"eye{save_as}.tmp"
        with open(tmp, "wb") as handle:
            pickle.dump((kept, nodes), handle)
        tmp.rename(cache / f"eye{save_as}.pkl")
    record = dict(seed=seed, variant=variant, engine=engine, plexus_file=plexus.__file__, n_params=len(plexus.PARAMS), params=params, steps=int(state["step"]),
                  sites=int(len(state["pts"])), rows=int(len(table)), seconds_run_cpu=round(seconds_run, 2), seconds_wall=round(time.time() - w0, 2),
                  state=digest(state), nodes=digest(table))
    (out / f"{name}.json").write_text(json.dumps(record, indent=0, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))
    print(time.strftime("%H:%M:%S", time.gmtime()), f"grew eye {seed} under {variant} on the {engine} engine as a whole run: {record['steps']} steps, {record['rows']} rows, "
          f"{seconds_run:.1f} s CPU, {record['seconds_wall']:.1f} s wall", flush=True)


if __name__ == "__main__":
    main()
