"""Task 5: each of the six questions taken apart with my own readings.

    eval/venv/bin/python -I v6_effects.py        -> out/v6_effects.json

For every pair of sets that a question compares: the difference by each reading (own thresholds, equal marked
fractions, the graders' fraction on the grid and exactly, best single threshold, the validation part alone), its range
over the pairings of the trainings, what two trainings of one of the two sets differ by, and what else differs
between the two sets (pictures, labels, label fraction, grey, number of pictures; from out/v5_sets.json and the
records). Besides:
  spread     what two trainings of ONE set differ by, over all sets of a kind: the single differences and the SD of one
             training that they give (root of the mean square of the differences over two)
  marking    per set: what its label marks on its training and on its validation pictures, what its networks mark
             there and on real images, and what the graders mark
  room       per set: Dice at its own thresholds, at the graders' fraction, at its best single threshold
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402
import model as M  # noqa: E402

P = 100.0


def brief(p: dict, exact: dict | None = None) -> dict:
    o = {"a": p["a"], "b": p["b"], "test": p["test"], "pairings": len(p["pairings"])}
    for r in M.ALL_READINGS:
        o[r] = {"mean": P * p[r]["mean"], "min": P * p[r]["min"], "max": P * p[r]["max"], "yardstick": None if p["spread"][r] is None else P * p["spread"][r]}
    if exact is not None:
        o["graders_exact"] = {"mean": P * exact["graders"]["mean"], "min": P * exact["graders"]["min"], "max": P * exact["graders"]["max"],
                              "yardstick": None if exact["spread"]["graders"] is None else P * exact["spread"]["graders"]}
    o["b_at_a"] = P * float(np.mean([q["b_at_a"] for q in p["pairings"]]))
    o["a_at_b"] = P * float(np.mean([q["a_at_b"] for q in p["pairings"]]))
    o["marks_real_a"], o["marks_real_b"] = float(np.mean(p["marks_real_a"])), float(np.mean(p["marks_real_b"]))
    o["same_sign_in_every_pairing"] = {r: (p[r]["min"] > 0 or p[r]["max"] < 0) for r in M.ALL_READINGS}
    o["smallest_pairing_against_yardstick"] = {r: (None if p["spread"][r] is None else min(abs(p[r]["min"]), abs(p[r]["max"])) / max(p["spread"][r], 1e-9)) if (p[r]["min"] > 0 or p[r]["max"] < 0) else 0.0
                                               for r in ("row", "graders", "equal")}
    return o


def sets_facts(a: str, b: str, test: str, v5: dict) -> dict:
    """What else differs between two sets on a test: from the records and from v5_sets.json (round 2 sets)."""
    out = {}
    policy = L.POLICY[test]
    for side, tag in (("a", a), ("b", b)):
        n = M.of(tag, test)[0]
        e = v5["E_sets"].get(tag)
        row = {"n_train": n.rec["n_train"], "n_select": n.rec["n_select"], "label_fraction_train": n.rec["sim_label_fraction"],
               "label_fraction_val": float(np.mean([x.doc["own"]["val"]["label"] for x in M.of(tag, test)])),
               "marks_val": float(np.mean([x.doc["own"]["val"]["marks"] for x in M.of(tag, test)])),
               "marks_real": float(np.mean([x.own_fraction for x in M.of(tag, test)])), "thresholds": [x.thr for x in M.of(tag, test)]}
        if e:
            row["grey_mean_train"], row["grey_sd_train"], row["grey_median_train"] = e["grey_train"]["mean"], e["grey_train"]["sd"], e["grey_train"]["median"]
            row["label_fraction_train_v5"] = e[policy]["train"]
            row["marks_train"] = float(np.mean([x.doc["own"]["train"]["marks"] for x in M.of(tag, test)]))
        out[side] = row
    return out


def main() -> int:
    v5 = json.loads((L.OUT / "v5_sets.json").read_text())
    out: dict = {}

    # ---- spread between two trainings of one set
    spread = {}
    kinds = {"octa500_3m inner sets": ("octa500_3m", lambda t: t.startswith("r2_") and "_inner" in t), "octa500_3m superficial sets (the other slab)": ("octa500_3m", lambda t: t.startswith("r2_") and t.endswith("_svc")),
             "rose1_svc": ("rose1_svc", lambda t: t.startswith("r2_")), "giarratano": ("giarratano", lambda t: t.startswith("r2_"))}
    for name, (test, pick) in kinds.items():
        rows = {}
        for tag in M.tags_of(test):
            if pick(tag) and len(M.of(tag, test)) == 2:
                s = M.between_seeds(tag, test)
                se = M.between_seeds(tag, test, exact=True)
                rows[tag] = {"row": P * s["row"], "equal": P * s["equal"], "graders": P * s["graders"], "graders_exact": P * se["graders"], "best": P * s["best"],
                             "marks_real": [n.own_fraction for n in M.of(tag, test)]}
        o = {"sets": rows, "n": len(rows)}
        for r in ("row", "equal", "graders", "graders_exact", "best"):
            d = np.array([abs(v[r]) for v in rows.values()])
            o[r] = {"largest": float(d.max()), "median": float(np.median(d)), "sd_of_one_training": float(np.sqrt(np.mean(d**2) / 2.0)),
                    "sd_of_one_training_without_the_largest": float(np.sqrt(np.mean(np.sort(d)[:-1] ** 2) / 2.0)) if len(d) > 1 else None}
        spread[name] = o
    out["spread"] = spread

    # ---- the questions
    q: dict = {}

    def add(key: str, a: str, b: str, test: str) -> None:
        p = M.set_pair(a, b, test)
        if p is None:
            return
        o = brief(p, M.set_pair(a, b, test, exact=True))
        o["sets"] = sets_facts(a, b, test, v5)
        q.setdefault(key, {})[f"{a}|{b}|{test}"] = o

    for d in M.DESIGNS:
        add("Q1", f"r2_{d}_loss_inner", f"r2_{d}_loss_svc", "octa500_3m")
    add("Q1_all", "r2_units_all_inner", "r2_units_all_svc", "octa500_3m")
    for test, slab in (("octa500_3m", "inner"), ("rose1_svc", "svc"), ("giarratano", "svc"), ("octa500_3m", "svc")):
        for i, a in enumerate(M.DESIGNS):
            for b in M.DESIGNS[i + 1:]:
                add(f"Q2_{test}_{slab}", f"r2_{a}_loss_{slab}", f"r2_{b}_loss_{slab}", test)
    for test in M.MASK_TESTS:
        for d in ("units", "sprouts"):
            slab = "inner" if test == "octa500_3m" else "svc"
            add(f"Q3_{test}", f"r2_{d}_all_{slab}", f"r2_{d}_loss_{slab}", test)
    add("Q3_octa500_3m_svc", "r2_units_all_svc", "r2_units_loss_svc", "octa500_3m")
    for d in ("units", "sprouts"):
        add("Q4", f"r2_{d}_loss_inner_large2", f"r2_{d}_loss_inner", "octa500_3m")
    for test in M.MASK_TESTS:
        for a in ("r2_units_all_svc", "r2_units_loss_svc", "r2_units_loss_inner", "r2_units_all_inner"):
            for b in ("pilot_units_export_svc", "pilot_units_physics_svc"):
                add("Q5", a, b, test)
    # summaries over the pairs of a question
    for key, pairs in list(q.items()):
        ps = [M.set_pair(*k.split("|")) for k in pairs]
        s = M.summarise(ps)
        q[key + "__summary"] = {r: {"mean": P * s[r]["mean"], "min": P * s[r]["min"], "max": P * s[r]["max"], "yardstick": None if s[r]["spread"] is None else P * s[r]["spread"]} for r in M.ALL_READINGS} | {
            "pairings": s["pairings"], "marks_real_a": s["marks_real_a"], "marks_real_b": s["marks_real_b"]}
    out["questions"] = q

    # ---- marking and room, per set
    marking = {}
    for test in M.MASK_TESTS:
        for tag in M.tags_of(test):
            r = M.set_row(tag, test)
            m = {"label_train": r["set_label_fraction"], "label_val": float(np.mean(r["label_own"])), "marks_val": float(np.mean(r["marks_own"])),
                 "marks_train": float(np.mean(r["marks_train"])) if r["marks_train"] else None, "marks_real": float(np.mean(r["marks_real"])), "graders_mark": r["graders_mark"],
                 "own": float(np.mean(r["own"])), "graders": float(np.mean(r["graders"])), "graders_exact": float(np.mean(r["graders_exact"])), "best": float(np.mean(r["best"])),
                 "best_fine": float(np.mean(r["best_fine"])), "own_val": float(np.mean(r["own_val"])), "graders_val": float(np.mean(r["graders_val"])),
                 "thresholds": r["thresholds"], "graders_threshold": r["graders_exact_threshold"]}
            m["real_over_val"] = m["marks_real"] / m["marks_val"]
            m["real_over_label_train"] = m["marks_real"] / m["label_train"]
            m["real_over_graders"] = m["marks_real"] / m["graders_mark"]
            m["val_over_label_val"] = m["marks_val"] / m["label_val"]
            m["train_over_label_train"] = None if m["marks_train"] is None else m["marks_train"] / m["label_train"]
            m["room_own_to_best"] = P * (m["best"] - m["own"])
            marking[f"{tag}|{test}"] = m
    out["marking"] = marking
    out["largest_difference_graders_grid_against_exact"] = float(max(abs(m["graders"] - m["graders_exact"]) for m in marking.values()))
    out["largest_difference_best_grid_against_fine"] = float(max(abs(m["best"] - m["best_fine"]) for m in marking.values()))
    (L.OUT / "v6_effects.json").write_text(json.dumps(out, indent=1))

    def line(k: str, o: dict) -> str:
        f = lambda r: f"{o[r]['mean']:+.1f} ({o[r]['min']:+.1f} to {o[r]['max']:+.1f}; y {o[r]['yardstick'] if o[r]['yardstick'] is None else round(o[r]['yardstick'], 1)})"  # noqa: E731
        return f"{k}: row {f('row')} | equal {f('equal')} | graders {f('graders')} | exact {o['graders_exact']['mean']:+.1f} | best {f('best')} | val {o['row_val']['mean']:+.1f} / {o['graders_val']['mean']:+.1f}"

    for key, pairs in q.items():
        if key.endswith("__summary"):
            print(key, {r: (round(pairs[r]["mean"], 1), round(pairs[r]["min"], 1), round(pairs[r]["max"], 1), None if pairs[r]["yardstick"] is None else round(pairs[r]["yardstick"], 1)) for r in M.ALL_READINGS})
        else:
            for k, o in pairs.items():
                print(key, line(k, o))
                print("     sets:", json.dumps({s: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in o["sets"][s].items()} for s in ("a", "b")}))
    for name, o in spread.items():
        print("SPREAD", name, o["n"], {r: {k: round(v, 2) for k, v in o[r].items() if v is not None} for r in ("row", "equal", "graders", "graders_exact", "best")})
    print("largest difference of the graders' reading, grid against exact:", out["largest_difference_graders_grid_against_exact"], "best grid against fine:", out["largest_difference_best_grid_against_fine"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
