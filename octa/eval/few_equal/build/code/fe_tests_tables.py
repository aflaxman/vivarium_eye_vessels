"""Planted test of the table maker on HAND-MADE records (no PyTorch, no real number): section `tables` of tests_out/results.json.

    python -I -B fe_tests_tables.py

In a root of its own (tests_out/tables) every cell of OCTA-500 at k = 1, 5, 20 gets a made-up record whose scores are
set by hand, so that the answer of every rule of the addendum's section 4 is known beforehand:
  nullcurves            both trainings equal to scratch but for mixed signs        -> nothing, nothing -> no difference shown
  kreitner              both trainings +0.020 at 0.0003, level at 0.002            -> it depends on the rate
  g1lumen_units_inner   both trainings +0.020 in every draw at both rates          -> helps (and carried)
  g1_units_inner        training 1 +0.020, training 2 level, at both rates         -> it depends on the training
  kreitnerstroke        -0.020 at both rates (one training)                        -> costs
and at k = 5 the lead of g1lumen_units_inner is 0.0104 and rests on ONE validation image (-> up, THIN).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "tests_out" / "tables"
os.environ["FEW_EQUAL_ROOT"] = str(ROOT)
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
from fe_tests import Section  # noqa: E402


def record(plan: dict, sha: str, variant: str, test: str, k: int, draw: int, init: str, rows: list[float], fit: float) -> dict:
    steps, lr = fd_plan.numbers(plan, variant, k, init)
    ids = plan["draw_ids"][test][str(k)][draw]
    m = sum(rows) / len(rows)
    summ = {"dice": {"mean": m}, "pred_fraction": {"mean": 0.1}}
    return {"name": fd_plan.record_name({"variant": variant, "test": test, "k": k, "draw": draw, "init": init}), "stage": "few_labels_equal", "variant": variant, "test_set": test, "k": k,
            "draw": draw, "init": init, "primary": "dice", "summary": summ, "per_image": [{"sid": s, "dice": x} for s, x in zip(plan["scored_ids"][test], rows)],
            "wider_grid": {"summary": summ, "select_score": fit, "threshold": 0.5, "per_image": []}, "select_score": fit, "loss_last": 0.3, "loss_first": 1.0, "threshold": 0.5,
            "threshold_at_end_of_grid": False, "output_check": {"ceiling": False, "pictures_with_nothing_marked": 0}, "lr": lr, "steps": steps, "crop": plan["window_px"], "batch": plan["batch"],
            "seed": plan["seed_base"] + draw, "threads": 1, "parameters": 118305, "losses": [0.0] * steps, "fine_tuned_weights_kept": False,
            "init_weights": None if init == "scratch" else {"sha256": plan["starts"][test][init]["sha256"]}, "scored_ids": plan["scored_ids"][test], "train_ids": ids,
            "trained_on": ids, "addendum_sha256": sha, "code_sha256": {"hand": "made"}}


def main() -> int:
    for d in (fd_paths.RUNS, fd_paths.LOGS):
        d.mkdir(parents=True, exist_ok=True)
    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    fd_paths.ADDENDUM.write_text((fd_paths.REAL_ROOT / "addendum.md").read_text())
    plan, sha = fd_plan.load()
    test, n = "octa500_3m", 10
    base = {0: 0.80, 1: 0.82, 2: 0.81}
    lift = {  # (start, variant) -> what is added to scratch's score on every validation image, per draw
        ("nullcurves", "fast"): (0.003, -0.002, 0.001), ("nullcurves", "slow"): (-0.001, 0.002, -0.003),
        ("nullcurves_t2", "fast"): (0.001, 0.002, -0.004), ("nullcurves_t2", "slow"): (0.002, -0.001, 0.001),
        ("kreitner", "fast"): (0.001, -0.001, 0.002), ("kreitner", "slow"): (0.020, 0.021, 0.019),
        ("kreitner_t2", "fast"): (-0.002, 0.001, 0.001), ("kreitner_t2", "slow"): (0.022, 0.018, 0.020),
        ("g1lumen_units_inner", "fast"): (0.020, 0.022, 0.018), ("g1lumen_units_inner", "slow"): (0.021, 0.019, 0.020),
        ("g1lumen_units_inner_t2", "fast"): (0.019, 0.020, 0.021), ("g1lumen_units_inner_t2", "slow"): (0.020, 0.020, 0.023),
        ("g1_units_inner", "fast"): (0.020, 0.021, 0.019), ("g1_units_inner", "slow"): (0.020, 0.019, 0.021),
        ("g1_units_inner_t2", "fast"): (0.001, -0.001, 0.001), ("g1_units_inner_t2", "slow"): (0.000, 0.001, -0.002),
        ("kreitnerstroke", "fast"): (-0.020, -0.019, -0.021), ("kreitnerstroke", "slow"): (-0.021, -0.020, -0.019),
    }
    for k in (1, 5, 20):
        for draw in plan["draws"]:
            for variant in ("fast", "slow"):
                s0 = base[draw] - (0.01 if variant == "slow" else 0.0)  # scratch at 0.0003 is one point under scratch at 0.002
                recs = {"scratch": [s0] * n}
                for (init, v), add in lift.items():
                    if v == variant:
                        rows = [s0 + add[draw]] * n
                        if k == 5 and init.startswith("g1lumen_units_inner") and variant == "fast":
                            rows = [s0] * (n - 1) + [s0 + 0.104]  # a lead of 0.0104 that rests on the last validation image alone
                        recs[init] = rows
                for init, rows in recs.items():
                    fit = 0.9 if variant == "fast" else 0.85  # the k images choose 0.002 for every arm
                    rec = record(plan, sha, variant, test, k, draw, init, rows, fit)
                    (fd_paths.RUNS / f"{rec['name']}.json").write_text(json.dumps(rec))
    import fe_tables

    doc = fe_tables.build()
    md = fe_tables.markdown(doc, plan)
    (ROOT / "results.md").write_text(md)
    t = doc["tests"][test]
    s = Section("tables")
    s.check("180 hand-made records are read and none is a problem", doc["n_trainings"] == 180 and not doc["problems"], str(doc["problems"][:2]))
    k1 = t["k"]["1"]
    want = {"nullcurves": ("nothing", "nothing", "no difference shown"), "kreitner": ("nothing", "up", "it depends on the rate"), "g1lumen_units_inner": ("up", "up", "helps"),
            "g1_units_inner": ("differ", "differ", "it depends on the training"), "kreitnerstroke": ("down", "down", "costs")}
    for sname, (fast, slow, st) in want.items():
        got = k1["sets"][sname]
        s.check(f"k = 1, {sname}: {fast} at 0.002, {slow} at 0.0003 -> {st}", (got["fast"], got["slow"], got["statement"]) == (fast, slow, st), str((got["fast"], got["slow"], got["statement"])))
    d = k1["vs_scratch"]["g1lumen_units_inner"]["fast"]
    s.check("the paired difference, its mean and spread are those worked out by hand (0.020, 0.022, 0.018 -> 0.0200 ± 0.0020)",
            all(abs(a - b) < 1e-12 for a, b in zip(d["per_draw"], (0.020, 0.022, 0.018))) and abs(d["mean"] - 0.02) < 1e-12 and abs(d["sd"] - 0.002) < 1e-12)
    s.check("the range without one image of a difference that is the same on every image is that difference", all(abs(x - 0.02) < 1e-12 for x in d["without_one_image"]) and d["mark"] == "")
    u = k1["vs_scratch"]["kreitner"]["first_test_unequal"]
    s.check("the first test's unequal difference is start at 0.0003 minus scratch at 0.002 (+0.020 - 0.010 = +0.010) and its two parts add up",
            abs(u["mean"] - 0.010) < 1e-12 and k1["parts"]["kreitner"]["per_draw_sum_is_exact"] and abs(k1["parts"]["kreitner"]["scratch_slow_minus_scratch_fast"] + 0.01) < 1e-12)
    s.check("the rate effect of scratch is +0.010 (0.002 minus 0.0003) and reads up", abs(k1["rate_effect"]["scratch"]["mean"] - 0.01) < 1e-12 and k1["rate_effect"]["scratch"]["reading"] == "up")
    c = k1["vs_scratch"]["kreitner"]["chosen"]
    s.check("chosen on the k images: every arm at 0.002 (higher score on the k images), so the column is the 0.002 column",
            k1["chosen_counts"]["kreitner"]["chose_0.002"] == 3 and abs(c["mean"] - k1["vs_scratch"]["kreitner"]["fast"]["mean"]) < 1e-12 and k1["sets"]["kreitner"]["chosen"] == "nothing")
    ap = k1["sets"]["g1_units_inner"]["apart"]["fast"]
    s.check("what two trainings lie apart: training 1 minus training 2 of g1_units_inner at 0.002 is +0.0197", abs(ap["mean"] - (0.019 + 0.022 + 0.018) / 3) < 1e-12)
    thin = t["k"]["5"]["vs_scratch"]["g1lumen_units_inner"]["fast"]
    s.check("k = 5: a lead of 0.0104 that rests on one validation image reads up and is marked THIN (0.0 without that image)",
            thin["reading"] == "up" and thin["mark"] == "THIN" and abs(thin["mean"] - 0.0104) < 1e-9 and abs(thin["without_one_image"][0]) < 1e-12)
    pr = {(p["a"], p["b"]): p for p in k1["pairs"]}
    p = pr[("g1lumen_units_inner", "kreitner")]
    s.check("a pair of sets: g1lumen minus kreitner is up in all four pairings at 0.002 and nothing in all four at 0.0003 -> it depends on the rate",
            (p["fast"], p["slow"], p["statement"]) == ("up", "nothing", "it depends on the rate") and len(p["pairings"]["fast"]) == 4)
    p = pr[("g1lumen_units_inner", "nullcurves")]
    s.check("g1lumen minus nullcurves: up in all four pairings at both rates -> a better start", (p["fast"], p["slow"], p["statement"]) == ("up", "up", "a better start"))
    p = pr[("g1_units_inner", "kreitner")]
    s.check("g1_units_inner minus kreitner: the pairings do not agree -> it depends on the training", p["statement"] == "it depends on the training")
    p = pr[("g1lumen_units_inner", "kreitnerstroke")]
    s.check("a pair with a set of one training has two pairings", len(p["pairings"]["fast"]) == 2 and p["statement"] == "a better start")
    o = t["over_k"]["sets"]
    s.check("over k: g1lumen helps at k = 1, 5, 20 -> carried, up; kreitner -> nothing carried, but carried at 0.0003",
            o["g1lumen_units_inner"]["carried"] == "carried, up" and o["kreitner"]["carried"] == "nothing" and o["kreitner"]["carried_at_0.0003"] == "carried, up" and o["kreitnerstroke"]["carried"] == "carried, down")
    s.check("rule 7: a gain of 0.020 at k = 1 is no more than a saving of training time; at k = 20 it speaks for better use of labels",
            "saving" in k1["sets"]["g1lumen_units_inner"]["labels_or_time"] and "better use" in t["k"]["20"]["sets"]["g1lumen_units_inner"]["labels_or_time"])
    s.check("the markdown is written and names every statement", all(w in md for w in ("helps", "costs", "it depends on the rate", "it depends on the training", "no difference shown", "THIN")))
    import fe_answer

    rtext = fe_answer.reading(doc, plan)
    (ROOT / "reading.md").write_text(rtext + "\n\n" + fe_answer.overview(doc, plan, test) + "\n\n" + fe_answer.by_rate(doc, plan, test, "1") + "\n\n" + fe_answer.block(md, test, "k = 5"))
    s.check("the reading that is set into the answer names each planted statement in its fixed form of words",
            all(w in rtext for w in ("**helps**", "**costs** (ONE TRAINING)", "**it depends on the rate**", "**it depends on the training**", "**no difference shown**", "Over k: carried, up")))
    for p in fd_paths.RUNS.glob("*.json"):  # the hand-made records are removed again: nothing of them can be taken for a result
        p.unlink()
    return 0 if s.save() else 1


if __name__ == "__main__":
    sys.exit(main())
