"""Verification, part 3: does the recommended rule keep the same tissue the same in two fields?

Eye 6001 is the only eye with a 6 mm field on disk, for all three designs of round 2. The rule is applied to
the 3 mm network and to the 6 mm network, each on its own (the colleague's twigs.apply), and the pieces whose
middle lies in the 3 mm field proper are compared with my own code: a piece is the same piece when both ends
agree to 1 nm in x, y and depth; it is the same in every respect when lumen (to 1e-12 mm), kind, bed and the
name of its role agree too.

Beyond the colleague's check: (1) the design "sprouts"; (2) what T3 decides per twig in each field (does the
pattern of its units, read from the description of the field, agree; does "something superficial hangs on
it" agree), for every twig that has a piece in the 3 mm field proper, whether or not the decision changes a
piece there; (3) the same comparison with the field proper shrunk and grown, to see how near the edge the
agreement ends.

    run.sh verify/code/two_fields.py [DESIGN ...]  -> verify/work/two_fields.json
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "code"))
import twigs as T  # noqa: E402

PREFIX = {"lobules": str(OCTA / "round2/lobules/networks/6001_fovea{mm}mm"), "fitted": str(OCTA / "round2/fitted/networks/6001_fovea{mm}mm"), "sprouts": str(OCTA / "round2/sprouts/networks/eye6001_{mm}mm_fovea")}
ENDS = ["x0", "y0", "z0", "x1", "y1", "z1"]


def table(net: T.Network) -> pd.DataFrame:
    n, s = net.nodes, net.segments
    q = np.round(np.c_[n["x"].to_numpy(float), n["y"].to_numpy(float), n["depth"].to_numpy(float)] * 1e6).astype(np.int64)
    a, b = s["a"].to_numpy(), s["b"].to_numpy()
    qa, qb = q[a], q[b]
    swap = (qa[:, 0] > qb[:, 0]) | ((qa[:, 0] == qb[:, 0]) & ((qa[:, 1] > qb[:, 1]) | ((qa[:, 1] == qb[:, 1]) & (qa[:, 2] > qb[:, 2]))))
    lo, hi = np.where(swap[:, None], qb, qa), np.where(swap[:, None], qa, qb)
    out = pd.DataFrame(np.c_[lo, hi], columns=ENDS)
    x, y = n["x"].to_numpy(float), n["y"].to_numpy(float)
    out["mx"], out["my"] = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    roles = net.meta["roles"]
    out["role"] = [roles[r] for r in s["role"].to_numpy()]
    out["drawn"] = out["role"].isin(["drawn vessel", "pathway vessel"])
    for c in ("radius", "kind", "bed"):
        out[c] = s[c].to_numpy()
    return out


def compare(small: pd.DataFrame, large: pd.DataFrame, half: float) -> dict:
    out = {}
    for name, first, second in (("small_in_large", small, large), ("large_in_small", large, small)):
        inside = first[(first["mx"].abs() <= half) & (first["my"].abs() <= half)]
        merged = inside.merge(second.drop_duplicates(ENDS), on=ENDS, how="left", suffixes=("", "_o"), indicator=True)
        there = merged["_merge"] == "both"
        diff = {c: there & (merged[c] != merged[c + "_o"]) for c in ("kind", "bed", "role")}
        diff["radius"] = there & ((merged["radius"] - merged["radius_o"]).abs() > 1e-12)
        any_diff = diff["radius"] | diff["kind"] | diff["bed"] | diff["role"]
        entry = {}
        for label, pick in (("drawn", merged["drawn"]), ("other", ~merged["drawn"])):
            entry[label] = {"pieces": int(pick.sum()), "not_there": int((pick & ~there).sum()), "different": int((pick & any_diff).sum()), **{f"different_{c}": int((pick & d).sum()) for c, d in diff.items()}}
        out[name] = entry
    return out


def decisions(net: T.Network, eye, cut: float, half: float) -> dict:
    """What T3 decides for every twig that has a piece in the field proper: pattern of its units, busy or not."""
    drawn = T.drawn_of(net, eye, cut)
    tree = drawn.tree
    patterns = T.units_of_twigs(net, tree)
    busy = T.twigs_that_serve_the_surface(net, drawn)
    x, y = net.nodes["x"].to_numpy(float), net.nodes["y"].to_numpy(float)
    a, b = net.segments["a"].to_numpy()[drawn.index], net.segments["b"].to_numpy()[drawn.index]
    inside = (np.abs(0.5 * (x[a] + x[b])) <= half) & (np.abs(0.5 * (y[a] + y[b])) <= half) & drawn.pathway
    bases = np.unique(tree.base[drawn.row[inside]])
    return {int(base): {"pattern": "".join(sorted(patterns.get(int(base), ""))), "has_units": int(base) in patterns, "busy": int(base) in busy, "dives": (int(base) in patterns and "S" not in patterns[int(base)] and int(base) not in busy)} for base in bases}


def main(designs: list[str]) -> None:
    eye = pickle.loads((HERE / "work" / "eyes" / "eye6001.pkl").read_bytes())
    path = HERE / "work" / "two_fields.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for design in designs:
        start = time.time()
        small, large = T.load(PREFIX[design].format(mm=3)), T.load(PREFIX[design].format(mm=6))
        entry = {"fields": {"small": small.meta["field"], "large": large.meta["field"]}, "units_listed": [len(small.meta.get("units", [])), len(large.meta.get("units", []))]}
        for rule in ("asdelivered", "T0", "T6@20", "T6+T3@20"):
            s1 = small if rule == "asdelivered" else T.apply(small, rule, eye)
            l1 = large if rule == "asdelivered" else T.apply(large, rule, eye)
            ts, tl = table(s1), table(l1)
            entry[rule] = {f"half_{half}": compare(ts, tl, half) for half in (1.3, 1.5, 1.7)}
            entry[rule]["t3"] = [s1.meta.get("t3"), l1.meta.get("t3")]
            del ts, tl
        ds, dl = decisions(small, eye, 20.0, 1.5), decisions(large, eye, 20.0, 1.5)
        common = sorted(set(ds) & set(dl))
        entry["t3_decisions_cut20"] = {
            "twigs_with_a_piece_in_the_field_proper": [len(ds), len(dl)], "in_both": len(common),
            "pattern_differs": int(sum(ds[b]["pattern"] != dl[b]["pattern"] for b in common)), "units_missing_in_small_only": int(sum((not ds[b]["has_units"]) and dl[b]["has_units"] for b in common)),
            "busy_differs": int(sum(ds[b]["busy"] != dl[b]["busy"] for b in common)), "decision_differs": int(sum(ds[b]["dives"] != dl[b]["dives"] for b in common)),
            "dive_in_small": int(sum(ds[b]["dives"] for b in common)), "dive_in_large": int(sum(dl[b]["dives"] for b in common)),
            "examples_of_differing_decisions": [{"base_row": b, "small": ds[b], "large": dl[b]} for b in common if ds[b]["dives"] != dl[b]["dives"]][:10],
        }
        entry["seconds"] = round(time.time() - start, 1)
        result[design] = entry
        path.write_text(json.dumps(result, indent=1, default=float) + "\n")
        print(design, json.dumps({k: (v if k in ("t3_decisions_cut20", "units_listed", "fields") else {h: v[h] for h in v if h.startswith("half_1.5") or h == "t3"}) for k, v in entry.items() if k != "seconds"}, default=float), flush=True)
        del small, large


if __name__ == "__main__":
    main(sys.argv[1:] or ["lobules", "fitted", "sprouts"])
