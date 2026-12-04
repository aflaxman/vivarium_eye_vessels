"""Is the U eye of the patched copy the eye of the PINNED engine? Leaf by leaf, by a walk of my own (no digest function
of another stage): my whole run of the pinned engine (wt/engine_pin/src) against my whole run of the patched copy under
U.json, both made by v_grow.py in fresh processes; and the pinned run's digests against the BUILDER'S digests of its U eye.

    octa/macula/bounded/build/py.sh -B verify/code/v_compare_eyes.py SEED [SEED ...]  ->  verify/work/v_pinned.json
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
GROWN = STAGE / "verify" / "work" / "grown"


def leaves(obj, path: str, out: dict) -> None:  # noqa: ANN001
    if isinstance(obj, pd.DataFrame):
        leaves(np.asarray(obj.index), path + "/@index", out)
        out[path + "/@columns"] = ("columns", tuple(map(str, obj.columns)))
        for column in obj.columns:
            leaves(obj[column].to_numpy(), f"{path}/{column}", out)
        leaves(dict(obj.attrs), path + "/@attrs", out)
    elif isinstance(obj, np.ndarray):
        if obj.dtype == object:
            leaves(obj.tolist(), path + "/@object", out)
        else:
            out[path] = ("array", obj.dtype.str, obj.shape, np.ascontiguousarray(obj).tobytes())
    elif isinstance(obj, dict):
        out[path + "/#keys"] = ("keys", tuple(sorted(map(str, obj))))
        for key in obj:
            leaves(obj[key], f"{path}/{key}", out)
    elif isinstance(obj, (list, tuple)):
        out[path + "/#len"] = ("len", len(obj), type(obj).__name__)
        for i, value in enumerate(obj):
            leaves(value, f"{path}/{i}", out)
    elif isinstance(obj, (bool, np.bool_)):
        out[path] = ("bool", bool(obj))
    elif isinstance(obj, (int, np.integer)):
        out[path] = ("int", int(obj))
    elif isinstance(obj, (float, np.floating)):
        out[path] = ("float", float(obj).hex())
    elif obj is None or isinstance(obj, str):
        out[path] = ("plain", repr(obj))
    elif hasattr(obj, "__dict__"):
        out[path + "/#type"] = ("type", type(obj).__name__)
        leaves(vars(obj), path, out)
    else:
        out[path] = ("other", type(obj).__name__, repr(obj))


def main() -> int:
    result = {}
    for seed in sys.argv[1:]:
        with open(GROWN / f"{seed}__U__pinned.pkl", "rb") as handle:
            pin_state, pin_table = pickle.load(handle)
        with open(GROWN / f"{seed}__U__patched.pkl", "rb") as handle:
            pat_state, pat_table = pickle.load(handle)
        row = {}
        for part, a, b in (("state", pin_state, pat_state), ("node_table", pin_table, pat_table)):
            la, lb = {}, {}
            leaves(a, "", la)
            leaves(b, "", lb)
            shared = sorted(set(la) & set(lb))
            differ = [k for k in shared if la[k] != lb[k]]
            row[part] = {"leaves_pinned": len(la), "leaves_patched": len(lb), "in_both": len(shared), "equal": len(shared) - len(differ),
                         "differ": [k for k in differ], "only_in_the_pinned": sorted(set(la) - set(lb)), "only_in_the_patched_count": len(set(lb) - set(la)),
                         "only_in_the_patched_first": sorted(set(lb) - set(la))[:8],
                         "differing_leaves_that_are_lists_of_keys": [k for k in differ if la[k][0] == "keys"]}
        pin_digest = json.loads((GROWN / f"{seed}__U__pinned.json").read_text())
        builder = json.loads((STAGE / "build" / "work" / "digests" / f"{seed}__U.json").read_text())
        for part, key in (("state", "state"), ("node_table", "nodes")):
            a, b = pin_digest[key], builder[key]
            shared = sorted(set(a) & set(b))
            row[part]["pinned_digests_against_the_builders_U"] = {"in_both": len(shared), "equal": sum(a[k] == b[k] for k in shared), "differ": [k for k in shared if a[k] != b[k]],
                                                                 "only_in_the_pinned": sorted(set(a) - set(b)), "only_in_the_builders_count": len(set(b) - set(a))}
        row["pinned_engine"] = pin_digest["plexus_file"]
        row["pinned_parameters"] = pin_digest["n_params"]
        row["patched_parameters"] = json.loads((GROWN / f"{seed}__U__patched.json").read_text())["n_params"]
        result[seed] = row
        s, n = row["state"], row["node_table"]
        print(f"eye {seed}: state: {s['equal']} of {s['in_both']} shared leaves equal (pinned has {s['leaves_pinned']}, patched {s['leaves_patched']}); differ {s['differ']}; only in the pinned {s['only_in_the_pinned']}; "
              f"only in the patched {s['only_in_the_patched_count']} ({s['only_in_the_patched_first']}); node table: {n['equal']} of {n['in_both']} equal, differ {n['differ']}")
        print(f"   pinned digests against the builder's U digests: state {s['pinned_digests_against_the_builders_U']['equal']} of {s['pinned_digests_against_the_builders_U']['in_both']} equal, "
              f"differ {s['pinned_digests_against_the_builders_U']['differ']}; node table {n['pinned_digests_against_the_builders_U']['equal']} of {n['pinned_digests_against_the_builders_U']['in_both']}; "
              f"parameters pinned {row['pinned_parameters']}, patched {row['patched_parameters']}")
    (STAGE / "verify" / "work" / "v_pinned.json").write_text(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
