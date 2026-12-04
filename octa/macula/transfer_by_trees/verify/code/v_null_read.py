"""The null pair read by the rule fixed in log.md (10:05 and 10:14): U'' (the trees of U, another draw of the bed and of
the noise) minus the builder's U, seed by seed, in both readings; beside it the experiment's own pairs and the existing
set. Records only.

    /opt/vev/bin/python -I verify/code/v_null_read.py  ->  verify/work/v_null_read.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
RUNS, MINE = STAGE / "build" / "runs", STAGE / "verify" / "work" / "trainings"
SET = {"octa500_3m": "g1lumen_units_inner", "rose1_dvc": "g1_units_dvc", "giarratano": "g1_units_svc", "rose1_svc": "g1s_units_svc"}
KEY = {"octa500_3m": "dice", "rose1_dvc": "cl_f1", "giarratano": "dice", "rose1_svc": "dice"}
FLOOR = {"octa500_3m": 0.010, "rose1_dvc": 0.066, "giarratano": 0.010, "rose1_svc": 0.010}


def rule(d: list[float], floor: float) -> str:
    m, s = float(np.mean(d)), float(np.std(d, ddof=1))
    one = all(x > 0 for x in d) or all(x < 0 for x in d)
    return ("better" if m > 0 else "worse") if (one and abs(m) > s and not abs(m) < floor) else "nothing"


def builder(root: str, test: str, seed: int) -> dict:
    r = json.loads((RUNS / f"tbt__tbt_{root}_{SET[test]}__{test}__unet__s{seed}.json").read_text())
    k = KEY[test]
    return {"r1": float(np.mean([x[k] for x in r["per_image"]])), "r2": float(np.mean([x[k] for x in r["reading_2"]["per_image"]])), "thr1": r["threshold"], "thr2": r["reading_2"]["threshold"],
            "ceiling": r["output_check"]["ceiling"], "loss": r["loss_last"], "select": r["select_score"]}


def main() -> None:
    out = {}
    for test in SET:
        for null in ("null2", "null3"):
            files = [MINE / f"{null}_{test}_s{s}.json" for s in (0, 1, 2)]
            have = [f for f in files if f.exists()]
            if not have:
                continue
            rows = {"U": [builder("U", test, s) for s in (0, 1, 2)], "S": [builder("S", test, s) for s in (0, 1, 2)], "Bs": [builder("Bs", test, s) for s in (0, 1, 2)]}
            mine = [json.loads(f.read_text()) for f in have]
            null_rows = [{"r1": m["primary_1"], "r2": m["primary_2"], "thr1": m["threshold_1"], "thr2": m["threshold_2"], "ceiling": m["ceiling"], "loss": m["loss_last"], "select": m["select_score_1"],
                          "best": m.get("best_on_validation", {}).get("score"), "regions": m.get("regions")} for m in mine]
            T: dict = {"seeds_of_the_null": [m["seed"] for m in mine], "null": null_rows, "builders": rows, "floor": FLOOR[test]}
            seeds = [m["seed"] for m in mine]
            for reading in ("r1", "r2"):
                d = [n[reading] - rows["U"][s][reading] for n, s in zip(null_rows, seeds)]
                T[f"null_minus_U_{reading}"] = {"d": d, "mean": float(np.mean(d)), "sd": float(np.std(d, ddof=1)) if len(d) > 1 else None, "by_the_rule_of_one_reading": rule(d, FLOOR[test]) if len(d) == 3 else None}
                for ch in ("S", "Bs"):
                    dd = [rows[ch][s][reading] - rows["U"][s][reading] for s in (0, 1, 2)]
                    T[f"{ch}_minus_U_{reading}"] = {"d": dd, "mean": float(np.mean(dd)), "sd": float(np.std(dd, ddof=1))}
                    dn = [rows[ch][s][reading] - n[reading] for n, s in zip(null_rows, seeds)]
                    T[f"{ch}_minus_null_{reading}"] = {"d": dn, "mean": float(np.mean(dn)), "sd": float(np.std(dn, ddof=1)) if len(dn) > 1 else None, "by_the_rule_of_one_reading": rule(dn, FLOOR[test]) if len(dn) == 3 else None}
            if len(have) == 3:
                a, b = T["null_minus_U_r1"]["by_the_rule_of_one_reading"], T["null_minus_U_r2"]["by_the_rule_of_one_reading"]
                T["null_minus_U_by_the_rule"] = a if a == b and a != "nothing" else "nothing"
                m1, m2 = abs(T["null_minus_U_r1"]["mean"]), abs(T["null_minus_U_r2"]["mean"])
                biggest = max(abs(x) for r in ("r1", "r2") for x in T[f"null_minus_U_{r}"]["d"])
                T["case"] = "a" if T["null_minus_U_by_the_rule"] != "nothing" else ("b" if max(m1, m2) < FLOOR[test] / 2 and biggest < FLOOR[test] else "c")
                for ch in ("S", "Bs"):
                    a, b = T[f"{ch}_minus_null_r1"]["by_the_rule_of_one_reading"], T[f"{ch}_minus_null_r2"]["by_the_rule_of_one_reading"]
                    T[f"{ch}_minus_null_by_the_rule"] = a if a == b and a != "nothing" else "nothing"
            out[f"{null}__{test}"] = T
            f4 = lambda v: "[" + ", ".join(f"{x:.4f}" for x in v) + "]"  # noqa: E731
            print(f"\n=== {null} on {test} ({len(have)} of 3 seeds; floor {FLOOR[test]})")
            print(f"  null r1 {f4([n['r1'] for n in null_rows])} thr {[n['thr1'] for n in null_rows]} | r2 {f4([n['r2'] for n in null_rows])} thr {[n['thr2'] for n in null_rows]} | ceiling {[n['ceiling'] for n in null_rows]} | loss {f4([n['loss'] for n in null_rows])} | select {f4([n['select'] for n in null_rows])}")
            for root in ("U", "S", "Bs"):
                print(f"  {root:4s} r1 {f4([x['r1'] for x in rows[root]])} | r2 {f4([x['r2'] for x in rows[root]])}")
            for reading in ("r1", "r2"):
                q = T[f"null_minus_U_{reading}"]
                print(f"  NULL minus U {reading}: {f4(q['d'])} mean {q['mean']:+.4f} sd {q['sd'] if q['sd'] is None else round(q['sd'], 4)}: {q['by_the_rule_of_one_reading']}   |  S minus U {T[f'S_minus_U_{reading}']['mean']:+.4f}, B* minus U {T[f'Bs_minus_U_{reading}']['mean']:+.4f}"
                      f"  |  S minus NULL {T[f'S_minus_null_{reading}']['mean']:+.4f} ({T[f'S_minus_null_{reading}']['by_the_rule_of_one_reading']}), B* minus NULL {T[f'Bs_minus_null_{reading}']['mean']:+.4f} ({T[f'Bs_minus_null_{reading}']['by_the_rule_of_one_reading']})")
            if "case" in T:
                print(f"  the null pair by the addendum's rule: {T['null_minus_U_by_the_rule']}; case ({T['case']}) of my rule; S minus null by the rule: {T['S_minus_null_by_the_rule']}; B* minus null: {T['Bs_minus_null_by_the_rule']}")
            if null_rows[0].get("regions"):
                for combo in ("middle__reading_1", "darkest__reading_1"):
                    print(f"  {combo}: " + "; ".join(f"{k} {f4([n['regions'][combo][k] for n in null_rows if n['regions'][combo][k] is not None])}" for k in ("inside_0.6_mm", "ring_0.6_to_1.4_mm", "outside_1.4_mm")))
    (STAGE / "verify" / "work" / "v_null_read.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
