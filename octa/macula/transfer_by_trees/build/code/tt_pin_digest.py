"""ONE whole run of one eye by the PINNED engine (wt/engine_pin/src, 124 parameters) in a fresh process, and a digest
of every leaf of its growth state and node table, to hold the U eyes of this experiment against.

    octa/macula/bounded/build/pyp.sh code/tt_pin_digest.py SEED       -> work/digests/<SEED>__pin.json
    octa/macula/bounded/build/py.sh  code/tt_pin_digest.py compare SEED [SEED ...]   -> prints, and work/digests/pin_against_U.json

compare: every leaf of the pinned run must be equal in the U eye of tt_eyes.py (a copy of the developed state closed
under U.json); the leaves that may differ are the lists of keys, which are longer in the patched copy.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tt_paths as tp  # noqa: E402


def run(seed: int) -> None:
    sys.path.insert(0, str(tp.BOUNDED / "code"))
    import common as bc  # the bounded stage's digest function

    from vivarium_eye_vessels.retina import geometry, network, plexus

    assert "/wt/engine_pin/src/" in plexus.__file__, plexus.__file__
    assert len(plexus.PARAMS) == 124, len(plexus.PARAMS)
    t0 = time.process_time()
    state = plexus.run(seed)
    t1 = time.process_time()
    table = geometry.vessel_nodes(state)
    nodes = network.vessel_network(state, seed)
    record = dict(seed=seed, engine=plexus.__file__, n_params=len(plexus.PARAMS), steps=int(state["step"]), rows=int(len(nodes)),
                  seconds_growth_cpu=round(t1 - t0, 2), seconds_tables_cpu=round(time.process_time() - t1, 2), state=bc.digest(state), nodes=bc.digest(table))
    (tp.WORK / "digests").mkdir(parents=True, exist_ok=True)
    path = tp.WORK / "digests" / f"{seed}__pin.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=0))
    tmp.rename(path)
    print(f"{time.strftime('%H:%M:%S', time.gmtime())} pinned engine, eye {seed}: {record['steps']} steps, {record['rows']} rows, growth {record['seconds_growth_cpu']} s CPU, "
          f"{len(record['state'])} + {len(record['nodes'])} leaves", flush=True)


def compare(seeds: list[int], root: str = "U") -> int:
    out, bad = {}, 0
    for seed in seeds:
        pin = json.loads((tp.WORK / "digests" / f"{seed}__pin.json").read_text())
        mine = json.loads((tp.WORK / "digests" / f"{seed}__{root}.json").read_text())
        row = {}
        for part in ("state", "nodes"):
            a, b = pin[part], mine[part]
            differ = sorted(k for k in a if a[k] != b.get(k))
            keys_only = [k for k in differ if k.endswith("/#keys")]
            other = [k for k in differ if not k.endswith("/#keys")]
            row[part] = dict(leaves_of_the_pinned_run=len(a), equal=len(a) - len(differ), lists_of_keys_that_differ=keys_only, other_leaves_that_differ=other, leaves_only_in_the_copy=len(set(b) - set(a)))
            bad += len(other)
        out[str(seed)] = row
        print(f"eye {seed}: state {row['state']['equal']} of {row['state']['leaves_of_the_pinned_run']} leaves of the pinned run equal in {root} (differ: {row['state']['lists_of_keys_that_differ']} {row['state']['other_leaves_that_differ'][:5]}); "
              f"node table {row['nodes']['equal']} of {row['nodes']['leaves_of_the_pinned_run']} (differ: {row['nodes']['lists_of_keys_that_differ']} {row['nodes']['other_leaves_that_differ'][:5]})")
    path = tp.WORK / "digests" / f"pin_against_{root}.json"
    known = json.loads(path.read_text()) if path.exists() else {}
    known.update(out)
    path.write_text(json.dumps(known, indent=1))
    print("leaves that differ and are no list of keys:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        args = sys.argv[2:]
        root = "U"
        if "--root" in args:
            root = args[args.index("--root") + 1]
            args = [a for i, a in enumerate(args) if a != "--root" and (i == 0 or args[i - 1] != "--root")]
        sys.exit(compare([int(s) for s in args], root))
    run(int(sys.argv[1]))
