"""Tests of the flow part (mh_flow.py).

    ./py.sh tests/test_flow.py            -> tests/results/test_flow.json; exit status 1 if a check fails

1. `ways` on small systems whose answer is known: two ways of different length that share the blood 3 : 1;
   a way that splits twice; a node that keeps half of what reaches it.
2. `rows` on the judge's stored result of sprouts 6001 gives the numbers of the judge's table (part F of
   round2/judging/anatomy/report.md, column sprouts).
3. The solve run from the harness on sprouts 6001 as delivered gives the judge's stored result again,
   number by number; and the ways followed down that flow give the mean way that the identity
   (sum of flow x length over the inflow) gives.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mh_flow as MF  # noqa: E402
import mh_net as N  # noqa: E402
import mh_paths as P  # noqa: E402

CHECKS: list = []


def check(name: str, got, want, tol: float = 0.0) -> None:
    if isinstance(want, (int, float)) and isinstance(got, (int, float, np.integer, np.floating)):
        ok = abs(float(got) - float(want)) <= tol
    else:
        ok = got == want
    CHECKS.append({"check": name, "got": got if not isinstance(got, (np.integer, np.floating)) else float(got), "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got}, want {want}" + (f" (+- {tol})" if tol else ""), flush=True)


def chain(nodes: list, total: float) -> tuple:
    """Pieces along a list of node numbers, of equal length, `total` mm in all."""
    a, b = np.array(nodes[:-1]), np.array(nodes[1:])
    return a, b, np.full(len(a), total / len(a))


def synthetic_ways() -> None:
    # node 0 on an artery, node 1 on a vein; way one 0-2-3-1 (0.3 mm, flow 3), way two 0-4-5-6-1 (0.7 mm, flow 1)
    a1, b1, l1 = chain([0, 2, 3, 1], 0.3)
    a2, b2, l2 = chain([0, 4, 5, 6, 1], 0.7)
    a, b, length = np.r_[a1, a2], np.r_[b1, b2], np.r_[l1, l2]
    flow = np.r_[np.full(3, 3.0), np.full(4, 1.0)]
    on_artery = np.zeros(7, bool)
    on_artery[0] = True
    w = MF.ways(a, b, length, flow, on_artery, particles=40_000)
    check("two ways 3 : 1: median (mm)", w["median_mm"], 0.3, 1e-12)
    check("two ways 3 : 1: mean (mm)", w["mean_mm"], 0.4, 0.004)
    check("two ways 3 : 1: mean by the identity (mm)", w["mean_by_the_identity_mm"], 0.4, 1e-12)
    check("two ways 3 : 1: 95th percentile (mm)", w["p95_mm"], 0.7, 1e-12)
    check("two ways 3 : 1: longest (mm)", w["longest_mm"], 0.7, 1e-12)
    check("two ways 3 : 1: no way lost", w["ways_lost"], 0)
    # the same with every piece stored against the flow (flow negative from a to b)
    w = MF.ways(b, a, length, -flow, on_artery, particles=40_000)
    check("pieces stored against the flow: median (mm)", w["median_mm"], 0.3, 1e-12)
    check("pieces stored against the flow: longest (mm)", w["longest_mm"], 0.7, 1e-12)
    # a way that carries a millionth of a millionth of the blood is not the longest way
    a3, b3, l3 = chain([0, 7, 8, 1], 5.0)
    w = MF.ways(np.r_[a, a3], np.r_[b, b3], np.r_[length, l3], np.r_[flow, np.full(3, 1e-12)], np.r_[on_artery, [False, False]], particles=40_000)
    check("a way with a trillionth of the blood does not count as the longest (mm)", w["longest_mm"], 0.7, 1e-12)
    # a tree that splits twice: 0 -> 2 (0.1 mm, flow 4); 2 -> 1 (0.1, flow 2); 2 -> 3 (0.2, flow 2); 3 -> 1 (0.1, flow 1); 3 -> 4 -> 1 (0.3 + 0.3, flow 1)
    a = np.array([0, 2, 2, 3, 3, 4])
    b = np.array([2, 1, 3, 1, 4, 1])
    length = np.array([0.1, 0.1, 0.2, 0.1, 0.3, 0.3])
    flow = np.array([4.0, 2.0, 2.0, 1.0, 1.0, 1.0])
    on_artery = np.array([True, False, False, False, False])
    w = MF.ways(a, b, length, flow, on_artery, particles=80_000)
    # ways: 0.2 (half of the blood), 0.4 (a quarter), 0.9 (a quarter): mean 0.425
    check("a way that splits twice: mean (mm)", w["mean_mm"], 0.425, 0.004)
    check("a way that splits twice: mean by the identity (mm)", w["mean_by_the_identity_mm"], 0.425, 1e-12)
    check("a way that splits twice: median (mm)", w["median_mm"], 0.2, 0.2 + 1e-12)  # half of the blood takes 0.2, the next quarter 0.4: the median lies on the step
    check("a way that splits twice: 95th percentile (mm)", w["p95_mm"], 0.9, 1e-12)
    check("a way that splits twice: longest (mm)", w["longest_mm"], 0.9, 1e-12)
    # a node on the way that keeps half of what reaches it (a vein that the way touches): 0 -> 2 (0.2, flow 2), 2 -> 1 (0.6, flow 1)
    w = MF.ways(np.array([0, 2]), np.array([2, 1]), np.array([0.2, 0.6]), np.array([2.0, 1.0]), np.array([True, False, False]), particles=40_000)
    check("a node that keeps half: mean (mm)", w["mean_mm"], 0.5, 0.004)
    check("a node that keeps half: mean by the identity (mm)", w["mean_by_the_identity_mm"], 0.5, 1e-12)
    check("a node that keeps half: longest (mm)", w["longest_mm"], 0.8, 1e-12)


def judges_table() -> None:
    stored = json.loads((P.OCTA / "round2" / "judging" / "anatomy" / "work" / "flow" / "sprouts_6001_fovea3.json").read_text())
    r = MF.rows(stored)
    # the column "sprouts" of part F of the judge's report, as printed there
    for key, want, tol in (
        ("F3 speed of red cells there (mm/s): median", 0.52, 0.005), ("F3 speed of red cells there (mm/s): mean", 0.823, 0.0005), ("F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel)", 15.2, 0.05),
        ("speed of red cells in the ring, three beds (mm/s): median", 0.59, 0.005), ("speed of red cells in the ring, three beds (mm/s): mean", 0.939, 0.0005),
        ("F4 SD over mean of capillary speed per vessel, superficial bed", 1.3, 0.05), ("F4 SD over mean of capillary speed per vessel, intermediate bed", 1.1, 0.05), ("F4 SD over mean of capillary speed per vessel, deep bed", 0.9, 0.05),
        ("F5 share of the capillary length below a tenth of the mean speed, superficial bed", 0.13, 0.005), ("F5 share of the capillary length below a tenth of the mean speed, intermediate bed", 0.088, 0.0005), ("F5 share of the capillary length below a tenth of the mean speed, deep bed", 0.094, 0.0005),
        ("F6 speed in the deep bed over that in the two beds above", 0.64, 0.005), ("F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean", 58.4, 0.05), ("F7 the same: highest", 206.0, 0.5),
        ("F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean", 46.0, 0.05), ("F7 share of arterial roots whose tree pressure lies below the solved one", 0.63, 0.005), ("F8 share of venous roots that give blood to the beds", 0.054, 0.0005),
        ("arterial roots per mm2 of what is saved", 35.9, 0.05), ("venous roots per mm2 of what is saved", 40.9, 0.05),
    ):  # fmt: skip
        check(f"the judge's table, sprouts: {key}", r[key], want, tol)
    return stored


def solve_again(stored: dict) -> None:
    prefix = P.OCTA / "round2" / "sprouts" / "networks" / "eye6001_3mm_fovea"
    result, flow_file = MF.solve(prefix, HERE / "work", "sprouts_6001_test")
    mine, theirs = MF.rows(result), MF.rows(stored)
    for key in theirs:
        check(f"solved again from the harness: {key}", mine[key], theirs[key], 1e-9 * max(abs(theirs[key] or 0.0), 1.0))
    net = N.load(prefix)
    w = MF.ways_of_a_network(net, flow_file)
    print("   ways down the flow of sprouts 6001:", json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in w.items()}))
    check("ways down the flow of sprouts 6001: the mean of the followed ways is the mean by the identity (ratio)", w["mean_mm"] / w["mean_by_the_identity_mm"], 1.0, 0.01)
    check("ways down the flow: none lost", w["ways_lost"], 0)
    check("ways down the flow: no ring of flow", w["nodes_in_a_ring_of_flow"], 0)
    check("ways down the flow: the longest way is at least the longest followed", bool(w["longest_mm"] >= w["longest_followed_mm"] - 1e-9), True)
    again = MF.ways_of_a_network(net, flow_file)
    check("ways down the flow: the same numbers when asked again", again == w, True)
    flow_file.unlink()
    (HERE / "work" / "sprouts_6001_test__flow.json").unlink()


if __name__ == "__main__":
    synthetic_ways()
    stored = judges_table()
    solve_again(stored)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "test_flow.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
