"""results.json and results.md of the pre-training test of round 2, from the run records and the readings of rescore.py.

    python -I report.py

Nothing is trained and no image is read: the harness's records (eval/runs_dev/dev__*.json) give every score at a
network's own threshold; out/rescore/ (rescore.py) gives the histograms of each network's output, from which the
Dice and the marked fraction at any other threshold follow. Development parts only.

How two networks a and b are compared on a test with a mask label (after the verifier's v6_effects.py):
  row       each at its own threshold (the records)
  equal     one moved to the other's marked fraction on the real images, both ways (no label is used for that)
  graders   both at the ONE threshold at which each marks, on average, what the graders mark
  best      each at its best single threshold (uses the real labels: a diagnosis)
Two sets with two seeds each give four pairings; a set's own two trainings give the yardstick.

Every table and number of results.md is written from results.json by this script. The sentences of the answers are in
code/prose/*.md; a number in them is a placeholder [[expression|format]] that is filled from the same document, so no
number of the report is typed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tlib  # noqa: E402
from rescore import EDGES, Curves, to_prob  # noqa: E402

HERE = tlib.V
RES = tlib.OUT / "rescore"
PROSE = HERE / "code" / "prose"
DESIGNS = ["units", "lobules", "sprouts", "fitted"]
MASK_TESTS = ["octa500_3m", "rose1_svc", "giarratano"]
TEST_WORDS = {"octa500_3m": "OCTA-500 3 mm (development part: eyes 10301 to 10450, 150 images; validation part 10441 to 10450)",
              "rose1_svc": "ROSE-1 superficial (development part: train folder 01 to 30, 30 images; validation part 26 to 30)",
              "giarratano": "Giarratano (development part: regions 1 to 30; validation part 22 to 30)",
              "rose1_dvc": "ROSE-1 deep (development part: train folder 01 to 30; validation part 26 to 30)"}
BAR_TAGS = {"nullcurves": "NULL SET (random curves, no anatomy)", "kreitner": "earlier simulator (Kreitner et al. 2024)",
            "kreitnerstroke": "earlier simulator's pictures with stroke labels"}
GRID_ENDS = (0.05, 0.95)
READINGS = ("row", "equal", "graders", "best")
# the same two readings on the validation part of the real set alone (OCTA-500: eyes 10441 to 10450; ROSE-1: 26 to 30; Giarratano: regions 22 to 30),
# the part that no label rule of a set was fitted on (the second large-vessel rule was set on eyes 10301 to 10440) and on which the filter was not searched
VAL_READINGS = ("row_val", "graders_val")
ALL_READINGS = READINGS + VAL_READINGS


def f3(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def pts(x) -> str:
    return "-" if x is None else f"{100.0 * x:+.1f}"


def apart(x) -> str:
    return "-" if x is None else f"{100.0 * abs(x):.1f}"


def per_seed(values: list[float], fmt=f3) -> str:
    if not values:
        return "-"
    if len(values) == 1:
        return fmt(values[0])
    return " / ".join(fmt(v) for v in values) + f" (mean {fmt(float(np.mean(values)))})"


class Net:
    """One trained network on one test: its record and, where rescore.py has run, its reading."""

    def __init__(self, rec: dict) -> None:
        self.rec = rec
        self.name, self.tag, self.test, self.seed = rec["name"], rec["sim_tag"], rec["test_set"], rec["seed"]
        self.thr = rec["threshold"]
        self.primary = rec["primary"]
        self.sids = [r["sid"] for r in rec["per_image"]]
        self.is_val = np.array([sid in set(rec["dev_parts"]["val"]) for sid in self.sids])
        self.own_primary = np.array([r[self.primary] for r in rec["per_image"]])
        self.own_fraction = float(np.mean([r["pred_fraction"] for r in rec["per_image"]]))
        self.label_fraction = float(np.mean([r["label_fraction"] for r in rec["per_image"]]))
        self.doc = None
        self.curves = None
        p = RES / f"{self.name}.json"
        if p.exists() and (RES / f"hist__{self.name}.npz").exists():
            self.doc = json.loads(p.read_text())
            if self.primary == "dice":
                h = np.load(RES / f"hist__{self.name}.npz")
                assert [str(s) for s in h["sids"]] == self.sids, self.name
                self.curves = Curves(h["hist_all"], h["hist_lab"], h["n_valid"], h["n_label"])

    # --- readings of a network with a mask label: each gives {"threshold", "fraction", "dice": per image}
    def own(self) -> dict:
        return {"threshold": self.thr, "fraction": self.own_fraction, "dice": self.own_primary}

    def at(self, j: int) -> dict:
        return {"threshold": to_prob(float(EDGES[j])), "fraction": float(self.curves.fraction[j]), "dice": self.curves.dice[:, j]}

    def at_fraction(self, f: float) -> dict:
        return self.at(self.curves.at_fraction(f))

    def graders(self) -> dict:
        return self.at_fraction(self.curves.label_fraction)

    def best(self) -> dict:
        return self.at(self.curves.best())


def cmp(a: dict, b: dict) -> dict:
    d = a["dice"] - b["dice"]
    return {"a": float(a["dice"].mean()), "b": float(b["dice"].mean()), "difference": float(d.mean()), "a_better_on": int((d > 0).sum()), "n": int(len(d)),
            "fraction_a": a["fraction"], "fraction_b": b["fraction"], "threshold_a": a["threshold"], "threshold_b": b["threshold"]}


def pair(a: Net, b: Net) -> dict:
    """a minus b by the four readings; None where a reading needs a histogram that is not there yet."""
    out = {"a": a.name, "b": b.name, "seed_a": a.seed, "seed_b": b.seed, "row": cmp(a.own(), b.own())}
    v = a.is_val
    out["row_val"] = {"difference": float((a.own()["dice"] - b.own()["dice"])[v].mean()), "a": float(a.own()["dice"][v].mean()), "b": float(b.own()["dice"][v].mean()), "n": int(v.sum())}
    if a.curves is None or b.curves is None:
        return out
    ga, gb = a.graders()["dice"], b.graders()["dice"]
    out["graders_val"] = {"difference": float((ga - gb)[v].mean()), "a": float(ga[v].mean()), "b": float(gb[v].mean()), "n": int(v.sum())}
    out["b_at_a's_fraction"] = cmp(a.own(), b.at_fraction(a.own_fraction))
    out["a_at_b's_fraction"] = cmp(a.at_fraction(b.own_fraction), b.own())
    out["equal"] = {"difference": 0.5 * (out["b_at_a's_fraction"]["difference"] + out["a_at_b's_fraction"]["difference"])}
    out["graders"] = cmp(a.graders(), b.graders())
    out["best"] = cmp(a.best(), b.best())
    return out


def set_pair(nets: dict, a_tag: str, b_tag: str, test: str) -> dict | None:
    """Set a minus set b on one test: every pairing of their seeds, the mean and the range of each reading, and the yardstick."""
    a = [nets[k] for k in sorted(nets) if k[0] == a_tag and k[1] == test]
    b = [nets[k] for k in sorted(nets) if k[0] == b_tag and k[1] == test]
    if not a or not b:
        return None
    pairings = [pair(x, y) for x in a for y in b]
    out: dict = {"a": a_tag, "b": b_tag, "test": test, "seeds_a": [x.seed for x in a], "seeds_b": [y.seed for y in b], "pairings": pairings}
    for r in ALL_READINGS:
        vals = [p[r]["difference"] for p in pairings if r in p]
        out[r] = {"mean": float(np.mean(vals)), "min": float(min(vals)), "max": float(max(vals)), "n": len(vals)} if vals else None
    out["between_seeds_a"] = seeds_of(nets, a_tag, test)
    out["between_seeds_b"] = seeds_of(nets, b_tag, test)
    spreads = {}
    for r in ALL_READINGS:
        v = [abs(s[r]) for s in (out["between_seeds_a"], out["between_seeds_b"]) if s and s.get(r) is not None]
        spreads[r] = max(v) if v else None
    out["largest_spread_between_two_trainings_of_one_set"] = spreads
    out["marks_real_a"] = [x.own_fraction for x in a]
    out["marks_real_b"] = [y.own_fraction for y in b]
    for side, ns in (("a", a), ("b", b)):
        for key, name in (("pred_fraction", "marks_own_pictures"), ("label_fraction", "label_own_pictures")):
            out[f"{name}_{side}"] = mean([n.doc["own_validation"][key] for n in ns if n.doc is not None])
        out[f"thresholds_{side}"] = [n.thr for n in ns]
        out[f"graders_threshold_{side}"] = [n.graders()["threshold"] for n in ns if n.curves is not None]
    return out


def summarise_pairs(pairs: dict) -> dict:
    """Several pairs of sets that answer one question: the mean of their means, the range over every pairing of seeds,
    whether the sign is the same in every pairing, and the largest distance between two trainings of one of the sets."""
    ps = [p for p in pairs.values() if p]
    out: dict = {"n_pairs_of_sets": len(ps), "pairings": sum(len(p["pairings"]) for p in ps),
                 "every_set_has_two_seeds": all(len(p["seeds_a"]) >= 2 and len(p["seeds_b"]) >= 2 for p in ps) if ps else False}
    for r in ALL_READINGS:
        got = [p for p in ps if p.get(r)]
        if not got:
            out[r] = None
            continue
        mins, maxs = [p[r]["min"] for p in got], [p[r]["max"] for p in got]
        sp = [p["largest_spread_between_two_trainings_of_one_set"][r] for p in got if p["largest_spread_between_two_trainings_of_one_set"].get(r) is not None]
        out[r] = {"mean": mean([p[r]["mean"] for p in got]), "min": min(mins), "max": max(maxs), "same_sign_in_every_pairing": min(mins) > 0 or max(maxs) < 0,
                  "largest_spread": max(sp) if sp else None, "means": {k: p[r]["mean"] for k, p in pairs.items() if p and p.get(r)}}
    for k in ("marks_real_a", "marks_real_b", "thresholds_a", "thresholds_b", "graders_threshold_a", "graders_threshold_b"):
        v = [x for p in ps for x in p[k]]
        out[k] = {"mean": mean(v), "min": min(v), "max": max(v)} if v else None
    for k in ("marks_own_pictures_a", "label_own_pictures_a", "marks_own_pictures_b", "label_own_pictures_b"):
        out[k] = mean([p[k] for p in ps if p[k] is not None])
    return out


def seeds_of(nets: dict, tag: str, test: str) -> dict | None:
    """The first training of a set minus its second, by the four readings (the yardstick)."""
    mine = [nets[k] for k in sorted(nets) if k[0] == tag and k[1] == test]
    if len(mine) < 2:
        return None
    worst: dict = {"n_seeds": len(mine)}
    for i in range(len(mine)):
        for j in range(i + 1, len(mine)):
            p = pair(mine[i], mine[j])
            for r in ALL_READINGS:
                if r in p and (worst.get(r) is None or abs(p[r]["difference"]) > abs(worst[r])):
                    worst[r] = p[r]["difference"]
    return worst


def reading_of_set(nets: dict, tag: str, test: str) -> dict | None:
    """Every seed of a set on a test with a mask label, reading by reading."""
    mine = [nets[k] for k in sorted(nets) if k[0] == tag and k[1] == test]
    if not mine:
        return None
    out: dict = {"tag": tag, "test": test, "seeds": [n.seed for n in mine], "thresholds": [n.thr for n in mine],
                 "own": [float(n.own_primary.mean()) for n in mine], "own_validation_part": [float(n.own_primary[n.is_val].mean()) for n in mine],
                 "marks_real": [n.own_fraction for n in mine], "graders_mark": mine[0].label_fraction,
                 "cldice_own": [n.rec["summary"]["cldice"]["mean"] for n in mine], "cl_recall_own": [n.rec["summary"]["cl_recall"]["mean"] for n in mine],
                 "cl_precision_own": [n.rec["summary"]["cl_precision"]["mean"] for n in mine], "cl_f1_t1_own": [n.rec["summary"]["cl_f1_t1"]["mean"] for n in mine],
                 "set_label_fraction": mine[0].rec.get("sim_label_fraction"), "warnings": mine[0].rec.get("warnings", []),
                 "threshold_at_an_end_of_the_grid": [n.thr in GRID_ENDS for n in mine], "n_train": mine[0].rec["n_train"], "steps": mine[0].rec["steps"]}
    done = [n for n in mine if n.curves is not None]
    out["read_again"] = len(done) == len(mine)
    if done:
        out["seeds_read_again"] = [n.seed for n in done]
        out["marks_own_pictures"] = [n.doc["own_validation"]["pred_fraction"] for n in done]
        out["label_on_own_pictures"] = [n.doc["own_validation"]["label_fraction"] for n in done]
        out["dice_on_own_pictures"] = [n.doc["own_validation"]["dice"] for n in done]
        g = [n.graders() for n in done]
        out["graders"] = [float(x["dice"].mean()) for x in g]
        out["graders_validation_part"] = [float(x["dice"][n.is_val].mean()) for x, n in zip(g, done)]
        out["graders_threshold"] = [x["threshold"] for x in g]
        b = [n.best() for n in done]
        out["best"] = [float(x["dice"].mean()) for x in b]
        out["best_threshold"] = [x["threshold"] for x in b]
        out["best_marks"] = [x["fraction"] for x in b]
        out["cldice_graders"] = [n.doc["readings"]["graders"]["cldice"] for n in done]
        out["cl_recall_graders"] = [n.doc["readings"]["graders"]["cl_recall"] for n in done]
        out["cl_precision_graders"] = [n.doc["readings"]["graders"]["cl_precision"] for n in done]
        out["cl_f1_t1_graders"] = [n.doc["readings"]["graders"]["cl_f1_t1"] for n in done]
        out["break_even"] = [n.doc["readings"]["break_even"]["dice"] for n in done]
        out["largest_output_on_real"] = [n.doc["outputs"]["largest_on_real"] for n in done]
        out["label_left_unmarked"] = [n.doc["outputs"]["label_left_unmarked"] for n in done]
        out["of_all_label_output_under_0.01"] = [n.doc["outputs"]["of_all_label_output_under_0.01"] for n in done]
        out["record_made_again_to"] = [n.doc["reproduce"]["dice"] for n in done]
        out["threshold_chosen_again_is_the_record's"] = [n.doc["threshold"]["same"] for n in done]
    return out


def mean(v) -> float | None:
    return None if not v else float(np.mean(v))


def filter_rows(test: str) -> dict | None:
    recs = [json.loads(p.read_text()) for p in sorted(tlib.RUNS_DEV.glob(f"dev__filter__{test}__*.json"))]
    if not recs:
        return None
    best = max(recs, key=lambda r: r["train_score"])  # as the harness's tables choose: the higher score of the search on its training images
    prim = best["primary"]
    val = set(best["dev_parts"]["val"])
    v = np.array([r[prim] for r in best["per_image"]])
    is_val = np.array([r["sid"] in val for r in best["per_image"]])
    return {"method": best["method"], "primary": prim, "whole": float(v.mean()), "validation_part": float(v[is_val].mean()), "training_part": float(v[~is_val].mean()),
            "marks_real": best["summary"]["pred_fraction"]["mean"], "cldice": best["summary"]["cldice"]["mean"], "cl_recall": best["summary"]["cl_recall"]["mean"],
            "cl_precision": best["summary"]["cl_precision"]["mean"], "cl_f1_t1": best["summary"]["cl_f1_t1"]["mean"],
            "n_dev_images_used_by_the_search": best["n_dev_images_used_by_the_search"], "record": best["name"],
            "extra": {**{k: best["summary"][k]["mean"] for k in ("cl_recall_t1", "zone_cl_f1", "zone_pred_fraction", "cl_f1", "zone_cl_precision", "dice_rose_tol", "zone_fraction") if k in best["summary"]},
                      "share_of_marks_in_zone": share_in_zone(best)}}


def set_order(tag: str) -> tuple:
    if tag in BAR_TAGS:
        return (0, list(BAR_TAGS).index(tag), "", "")
    if tag.startswith("pilot_"):
        return (1, 0, tag, "")
    parts = tag.split("_")  # r2_<design>_<form>_<slab>[_large2]
    slab = "_".join(parts[3:])
    return (2, ["inner", "inner_large2", "svc", "dvc"].index(slab) if slab in ("inner", "inner_large2", "svc", "dvc") else 9, parts[2], DESIGNS.index(parts[1]) if parts[1] in DESIGNS else 9)


def set_words(tag: str) -> str:
    if tag in BAR_TAGS:
        return BAR_TAGS[tag]
    if tag.startswith("pilot_"):
        inst = "picture-plane instrument" if "_export_" in tag else "thin-volume instrument"
        return f"`{tag}` (pilot: round 1 units, {inst}, {'superficial' if tag.endswith('svc') else 'deep'} slab)"
    return f"`{tag}`"


def against(a: dict | None, bar: dict | None, key: str) -> float | None:
    if not a or not bar or key not in a or key not in bar:
        return None
    return mean(a[key]) - mean(bar[key])


def build() -> dict:
    recs = [json.loads(p.read_text()) for p in sorted(tlib.RUNS_DEV.glob("dev__sim__*__unet__s*.json"))]
    recs = [r for r in recs if r["sim_tag"].startswith("r2_") or r["sim_tag"] in BAR_TAGS or r["sim_tag"].startswith("pilot_units_")]
    nets = {(r["sim_tag"], r["test_set"], r["seed"]): Net(r) for r in recs}
    doc: dict = {"written": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                 "mode": "development parts only: real training and validation parts; no test image was read, no few-label run exists",
                 "tests": {}, "questions": {}, "queue": queue_state(nets)}

    # ------------------------------------------------------------------ per test: every set beside the bar
    for test in MASK_TESTS:
        tags = sorted({k[0] for k in nets if k[1] == test}, key=set_order)
        rows = {t: reading_of_set(nets, t, test) for t in tags}
        flt = filter_rows(test)
        null, earlier, stroke = rows.get("nullcurves"), rows.get("kreitner"), rows.get("kreitnerstroke")
        for t, r in rows.items():
            if t in BAR_TAGS:
                continue
            r["against"] = {
                "filter_validation_part_own": None if flt is None else mean(r["own_validation_part"]) - flt["validation_part"],
                "filter_validation_part_graders": None if flt is None or "graders_validation_part" not in r else mean(r["graders_validation_part"]) - flt["validation_part"],
                "filter_whole_own": None if flt is None else mean(r["own"]) - flt["whole"],
                "filter_whole_graders": None if flt is None or "graders" not in r else mean(r["graders"]) - flt["whole"],
                "null_own": against(r, null, "own"), "null_graders": against(r, null, "graders"), "null_best": against(r, null, "best"),
                "earlier_own": against(r, earlier, "own"), "earlier_graders": against(r, earlier, "graders"), "earlier_best": against(r, earlier, "best"),
                "stroke_own": against(r, stroke, "own"), "stroke_graders": against(r, stroke, "graders"), "stroke_best": against(r, stroke, "best"),
            }
            r["between_seeds"] = seeds_of(nets, t, test)
        for t in BAR_TAGS:
            if rows.get(t):
                rows[t]["between_seeds"] = seeds_of(nets, t, test)
        doc["tests"][test] = {"filter": flt, "sets": rows, "order": tags}
    doc["tests"]["rose1_dvc"] = deep_table(nets)

    # ------------------------------------------------------------------ the questions
    q = doc["questions"]
    q["Q1_slab"] = {"what": "slab of both (inner) minus superficial slab (svc), form loss, same eyes and label rule, on OCTA-500",
                    "pairs": {d: set_pair(nets, f"r2_{d}_loss_inner", f"r2_{d}_loss_svc", "octa500_3m") for d in DESIGNS}}
    q["Q1_slab"]["summary"] = summarise_pairs(q["Q1_slab"]["pairs"])
    q["Q1_slab"]["extra_form_all"] = {"units": set_pair(nets, "r2_units_all_inner", "r2_units_all_svc", "octa500_3m")}
    q["Q2_pattern"] = {"what": "the four sources against each other, form loss",
                       "tests": {test: pattern(nets, test, "inner" if test == "octa500_3m" else "svc") for test in MASK_TESTS}}
    q["Q2_pattern"]["tests"]["octa500_3m_from_the_superficial_slab"] = pattern(nets, "octa500_3m", "svc")
    q["Q3_form"] = {"what": "every capillary (all) minus the stand-in loss (loss), units and sprouts",
                    "pairs": {f"{d}__{test}": set_pair(nets, f"r2_{d}_all_{'inner' if test == 'octa500_3m' else 'svc'}", f"r2_{d}_loss_{'inner' if test == 'octa500_3m' else 'svc'}", test)
                              for test in MASK_TESTS for d in ("units", "sprouts")}}
    q["Q3_form"]["summary"] = {test: summarise_pairs({k: v for k, v in q["Q3_form"]["pairs"].items() if k.endswith("__" + test)}) for test in MASK_TESTS}
    q["Q3_form"]["pairs"]["units__octa500_3m__superficial_slab"] = set_pair(nets, "r2_units_all_svc", "r2_units_loss_svc", "octa500_3m")
    q["Q4_label"] = {"what": "the second large-vessel rule (large2) minus the pilot's rule, inner sets, form loss, on OCTA-500",
                     "pairs": {d: set_pair(nets, f"r2_{d}_loss_inner_large2", f"r2_{d}_loss_inner", "octa500_3m") for d in ("units", "sprouts")}}
    q["Q4_label"]["summary"] = summarise_pairs(q["Q4_label"]["pairs"])
    q["Q5_renderer"] = {"what": "round 1 units through the renderer of round 2 minus the same design through the pilot's two instruments",
                        "pairs": {f"{a}__minus__{b}__{test}": set_pair(nets, a, b, test)
                                  for test in MASK_TESTS for a in ("r2_units_all_svc", "r2_units_loss_svc", "r2_units_loss_inner", "r2_units_all_inner")
                                  for b in ("pilot_units_export_svc", "pilot_units_physics_svc")}}
    q["Q5_renderer"]["pairs"] = {k: v for k, v in q["Q5_renderer"]["pairs"].items() if v is not None}
    q["Q6_deep"] = {"what": "the four deep sets, form loss, on ROSE-1 deep, one seed", "table": doc["tests"]["rose1_dvc"]}
    doc["progress"] = progress()
    # checks of the readings themselves: the histogram reading against the marks (rescore.py computes both), and the records made again
    mask = [n for n in nets.values() if n.doc is not None and n.primary == "dice"]
    deep = [n for n in nets.values() if n.doc is not None and n.primary != "dice"]
    doc["checks"] = {
        "networks_read_again": len(mask) + len(deep), "networks_with_a_mask_label": len(mask),
        "histogram_against_marks_largest_difference": max((abs(n.doc["readings"]["graders"]["dice"] - n.doc["readings"]["graders"]["dice_exact"]) for n in mask), default=None),
        "record_made_again_largest_difference_dice": max((n.doc["reproduce"]["dice"] for n in mask), default=None),
        "record_made_again_largest_difference_cl_f1": max((n.doc["reproduce"]["cl_f1"] for n in deep), default=None),
        "threshold_chosen_again_is_the_record's": sum(1 for n in mask + deep if n.doc["threshold"]["same"]),
        "round2_thresholds": sorted({n.thr for n in nets.values() if n.tag.startswith("r2_")}),
        "round2_thresholds_at_an_end_of_the_grid": sorted(n.name for n in nets.values() if n.tag.startswith("r2_") and n.thr in GRID_ENDS),
    }
    doc["yardstick"] = yardstick(nets)
    doc["inner_sets_ranked"] = rank_inner(doc)
    doc["table"] = structured_rows(doc)
    wrong = HERE / "out" / "wrong.json"
    doc["wrong"] = json.loads(wrong.read_text()) if wrong.exists() else None
    slab = HERE / "out" / "wrong_slab.json"  # the trial of 16:56: an inner against a superficial set (units, seed 0), kept for Q1
    doc["wrong_slab"] = json.loads(slab.read_text()) if slab.exists() else None
    return doc


def pattern(nets: dict, test: str, slab: str) -> dict:
    """The four designs on one test: each set by its readings, and every pair of designs."""
    tags = {d: f"r2_{d}_loss_{slab}" for d in DESIGNS}
    sets = {d: reading_of_set(nets, t, test) for d, t in tags.items()}
    for d, s in sets.items():
        if s:
            s["between_seeds"] = seeds_of(nets, tags[d], test)
    pairs = {}
    for i, a in enumerate(DESIGNS):
        for b in DESIGNS[i + 1:]:
            p = set_pair(nets, tags[a], tags[b], test)
            if p is not None:
                pairs[f"{a}__minus__{b}"] = p
    out: dict = {"sets": sets, "pairs": pairs, "slab": slab}
    for r in ("own", "graders", "best"):
        m = {d: mean(s[r]) for d, s in sets.items() if s and r in s}
        if len(m) >= 2:
            out[f"range_between_designs_{r}"] = {"highest": max(m, key=m.get), "lowest": min(m, key=m.get), "difference": max(m.values()) - min(m.values()), "means": m}
    spreads = {}
    for r in READINGS:
        v = [abs(p["largest_spread_between_two_trainings_of_one_set"][r]) for p in pairs.values() if p["largest_spread_between_two_trainings_of_one_set"].get(r) is not None]
        spreads[r] = max(v) if v else None
    out["largest_spread_between_two_trainings_of_one_set"] = spreads
    return out


def share_in_zone(rec: dict) -> float | None:
    """ROSE-1 deep: the share of a method's marked pixels that lies in the zone the graders traced in (the convex hull of their lines and
    3 px), per image and then the mean over the images that have marks. The zone is about 0.12 of an image, so 0.12 is what marks spread
    over the whole image give."""
    v = [r["zone_pred_fraction"] * r["zone_fraction"] / r["pred_fraction"] for r in rec["per_image"] if r.get("pred_fraction", 0) > 0 and "zone_fraction" in r]
    return float(np.mean(v)) if v else None


def deep_table(nets: dict) -> dict:
    test = "rose1_dvc"
    tags = sorted({k[0] for k in nets if k[1] == test}, key=set_order)
    rows = {}
    for t in tags:
        mine = [nets[k] for k in sorted(nets) if k[0] == t and k[1] == test]
        n = mine[0]
        s = n.rec["summary"]
        row = {"tag": t, "seeds": [x.seed for x in mine], "threshold": n.thr, "threshold_at_an_end_of_the_grid": n.thr in GRID_ENDS,
               "own": float(n.own_primary.mean()), "own_validation_part": float(n.own_primary[n.is_val].mean()),
               "cl_recall": s["cl_recall"]["mean"], "cl_precision": s["cl_precision"]["mean"], "cl_recall_t1": s["cl_recall_t1"]["mean"],
               "zone_cl_f1": s["zone_cl_f1"]["mean"], "marks_real": s["pred_fraction"]["mean"], "marks_in_zone": s["zone_pred_fraction"]["mean"],
               "graders_mark_grown": s["label_fraction"]["mean"], "set_label_fraction": n.rec.get("sim_label_fraction"), "warnings": n.rec.get("warnings", []),
               "select_score_on_its_own_validation_pictures": n.rec["select_score"], "read_again": n.doc is not None,
               "share_of_marks_in_zone": share_in_zone(n.rec), "zone_fraction": s["zone_fraction"]["mean"], "zone_cl_precision": s["zone_cl_precision"]["mean"],
               "dice_rose_tol": s["dice_rose_tol"]["mean"]}
        if n.doc is not None:
            d = n.doc
            row.update({"largest_output_on_real": d["outputs"]["largest_on_real"], "largest_output_on_own_validation": d["outputs"]["largest_on_own_validation"],
                        "marks_own_pictures": d["own_validation"]["pred_fraction"], "label_on_own_pictures": d["own_validation"]["label_fraction"],
                        "best_tried": d["readings"]["best"], "best_of_the_grid": d["readings"]["best_of_the_grid"], "graders": d["readings"]["graders"],
                        "sweep": [{k: r[k] for k in ("threshold", "cl_f1", "cl_precision", "cl_recall", "cl_recall_t1", "pred_fraction", "zone_pred_fraction")} for r in d["sweep"]],
                        "scores_over_the_grid_on_own_validation": d["threshold"]["scores_over_the_grid"], "record_made_again_to": d["reproduce"]["cl_f1"]})
        rows[t] = row
    return {"filter": filter_rows(test), "sets": rows, "order": tags}


def yardstick(nets: dict) -> list[dict]:
    out = []
    for test in MASK_TESTS:
        for tag in sorted({k[0] for k in nets if k[1] == test}, key=set_order):
            s = seeds_of(nets, tag, test)
            if s is not None:
                mine = [nets[k] for k in sorted(nets) if k[0] == tag and k[1] == test]
                out.append({"tag": tag, "test": test, "seeds": [n.seed for n in mine], "marks_real": [n.own_fraction for n in mine], **{r: s.get(r) for r in READINGS}})
    return out


def rank_inner(doc: dict) -> list[dict]:
    rows = doc["tests"]["octa500_3m"]["sets"]
    out = []
    for t, r in rows.items():
        if t.startswith("r2_") and "_inner" in t and r and "graders" in r:
            out.append({"tag": t, "graders": mean(r["graders"]), "own": mean(r["own"]), "best": mean(r["best"]), "seeds": r["seeds"]})
    return sorted(out, key=lambda x: -x["graders"])


def progress() -> dict:
    """Per question of the queue: how many of its trainings have a record, and which are missing (in the order of the queue)."""
    from run_queue import jobs  # the list of jobs and nothing else; importing it starts nothing

    out: dict = {"all": {"planned": 0, "done": 0, "missing": []}}
    for j in jobs():
        for key in (j["question"], "all"):
            q = out.setdefault(key, {"planned": 0, "done": 0, "missing": []})
            q["planned"] += 1
            if Path(j["record"]).exists():
                q["done"] += 1
            else:
                q["missing"].append(j["id"])
    return out


def queue_state(nets: dict) -> dict:
    log = HERE / "logs" / "queue_jobs.jsonl"
    jobs = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    trains = [j for j in jobs if not j["id"].startswith("post__")]
    r2 = [k for k in nets if k[0].startswith("r2_")]
    return {"trainings_with_a_record": len(r2), "trainings_planned": 54, "trainings_run_by_the_queue": len(trains), "failed": [j["id"] for j in trains if j["exit"] != 0 or not j.get("record_written")],
            "cpu_min": round(sum(j["cpu_user_s"] + j["cpu_sys_s"] for j in trains) / 60.0, 1), "wall_min": round(sum(j["wall_s"] for j in trains) / 60.0, 1),
            "largest_process_mb": max([j["peak_rss_mb"] for j in jobs], default=None), "post_steps_cpu_min": round(sum(j["cpu_user_s"] + j["cpu_sys_s"] for j in jobs if j["id"].startswith("post__")) / 60.0, 1),
            "read_again": sum(1 for k in r2 if nets[k].doc is not None)}


def structured_rows(doc: dict) -> list[dict]:
    """One line per set and test in the words of the summary that the coordinator's script reads."""
    out = []
    for test in MASK_TESTS:
        t = doc["tests"][test]
        for tag in t["order"]:
            r = t["sets"][tag]
            if not tag.startswith("r2_") or r is None:
                continue
            a = r["against"]
            ends = " (threshold at an end of the grid)" if any(r["threshold_at_an_end_of_the_grid"]) else ""
            other_slab = "; ".join(w for w in r["warnings"] if "slab" in w)
            out.append({
                "set": tag, "test": test + (f" ({other_slab})" if other_slab else ""), "seeds": ", ".join(str(s) for s in r["seeds"]),
                "score_at_its_threshold": f"Dice {per_seed(r['own'])} at {' / '.join(str(x) for x in r['thresholds'])}{ends}",
                "score_at_the_graders_fraction": (f"Dice {per_seed(r['graders'])} at the threshold {' / '.join(f'{x:.4f}' for x in r['graders_threshold'])}; best single threshold {per_seed(r['best'])}"
                                                  if "graders" in r else "not read again yet"),
                "marks_on_own_pictures_and_on_real": (f"own validation pictures {per_seed(r['marks_own_pictures'])} (its label there {f3(mean(r['label_on_own_pictures']))}); "
                                                      f"real images {per_seed(r['marks_real'])} (graders {f3(r['graders_mark'])})" if "marks_own_pictures" in r
                                                      else f"real images {per_seed(r['marks_real'])} (graders {f3(r['graders_mark'])})"),
                "against_filter": (f"validation part: {pts(a['filter_validation_part_own'])} points at its threshold, {pts(a['filter_validation_part_graders'])} at the graders' fraction "
                                   f"(filter {f3(t['filter']['validation_part'])}); whole development part, where the filter is optimistic: {pts(a['filter_whole_own'])} and {pts(a['filter_whole_graders'])}"),
                "against_null": f"{pts(a['null_own'])} points at its threshold, {pts(a['null_graders'])} at the graders' fraction (whole development part, means over seeds)",
                "against_earlier_simulator": (f"{pts(a['earlier_own'])} points at its threshold, {pts(a['earlier_graders'])} at the graders' fraction"
                                              + (f"; against its pictures with stroke labels {pts(a['stroke_own'])} and {pts(a['stroke_graders'])}" if a.get("stroke_own") is not None else "")),
            })
    d = doc["tests"]["rose1_dvc"]
    for tag in d["order"]:
        r = d["sets"][tag]
        if not tag.startswith("r2_"):
            continue
        null, earlier, flt = d["sets"].get("nullcurves"), d["sets"].get("kreitner"), d["filter"]
        out.append({
            "set": tag, "test": "rose1_dvc", "seeds": ", ".join(str(s) for s in r["seeds"]),
            "score_at_its_threshold": f"cl-F1@3 {f3(r['own'])} at {r['threshold']}" + (" (the end of the harness's grid)" if r["threshold_at_an_end_of_the_grid"] else ""),
            "score_at_the_graders_fraction": (f"cl-F1@3 {f3(r['graders']['cl_f1'])} at the threshold {r['graders']['threshold']:.4f} (marks {f3(r['graders']['pred_fraction'])}); best threshold tried "
                                              f"{f3(r['best_tried']['cl_f1'])} at {r['best_tried']['threshold']}; largest output on any real pixel {f3(r['largest_output_on_real'])}" if r["read_again"] else "not read again yet"),
            "marks_on_own_pictures_and_on_real": (f"own validation pictures {f3(r.get('marks_own_pictures'))} (its grown label there {f3(r.get('label_on_own_pictures'))}); "
                                                  f"real images {f3(r['marks_real'])}, in the labelled zone {f3(r['marks_in_zone'])} (graders' grown lines {f3(r['graders_mark_grown'])})"),
            "against_filter": f"{pts(r['own_validation_part'] - flt['validation_part'])} points of cl-F1@3 on the validation part (filter {f3(flt['validation_part'])}); whole development part {pts(r['own'] - flt['whole'])}",
            "against_null": "-" if not null else f"{pts(r['own'] - null['own'])} points of cl-F1@3 (null set {f3(null['own'])}; the test does not tell the null set from the earlier simulator)",
            "against_earlier_simulator": "-" if not earlier else f"{pts(r['own'] - earlier['own'])} points of cl-F1@3 (earlier simulator {f3(earlier['own'])}, which shows another slab)",
        })
    return out


# ---------------------------------------------------------------------------------------------- results.md

def md_test_table(test: str, t: dict) -> list[str]:
    L = [f"### {TEST_WORDS[test]}", ""]
    flt = t["filter"]
    g = next((r["graders_mark"] for r in t["sets"].values() if r), None)
    L.append(f"The graders mark {f3(g)} of an image on average. Dice, mean over the development images; a set with two seeds: seed 0 / seed 1 (mean). "
             "\"Own pictures\": the set's 9 validation pictures (eyes 6323 and 6324), at the network's own threshold.")
    L.append("")
    L.append("| trained on | seeds | Dice at its own threshold (threshold) | marks on its own pictures (its label there) | marks on the real images | Dice at the graders' mean fraction, one threshold (that threshold) "
             "| Dice at its best single threshold (that threshold) | clDice at its threshold / at the graders' fraction | cl-rec@3 / cl-prec@3 at the graders' fraction |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    if flt:
        L.append(f"| best filter ({flt['method'].replace('_', ' ')}; as it stands) | - | {f3(flt['whole'])} (optimistic on the training part; validation part {f3(flt['validation_part'])}) | - | {f3(flt['marks_real'])} | "
                 f"- (it marks {f3(flt['marks_real'])} as it stands) | - | {f3(flt['cldice'])} / - | {f3(flt['cl_recall'])} / {f3(flt['cl_precision'])} (as it stands) |")
    for tag in t["order"]:
        r = t["sets"][tag]
        if r is None:
            continue
        thr = " / ".join(str(x) for x in r["thresholds"]) + (" END OF GRID" if any(r["threshold_at_an_end_of_the_grid"]) else "")
        warn = "; ".join(w for w in r["warnings"] if "slab" in w)
        name = set_words(tag) + (f" ({warn})" if warn and tag.startswith("r2_") else "")
        if "graders" in r:
            name += "" if r["read_again"] else f" (read again: seed {', '.join(str(x) for x in r['seeds_read_again'])} only)"
            L.append(f"| {name} | {', '.join(str(s) for s in r['seeds'])} | {per_seed(r['own'])} ({thr}) | {per_seed(r['marks_own_pictures'])} ({f3(mean(r['label_on_own_pictures']))}) | {per_seed(r['marks_real'])} | "
                     f"{per_seed(r['graders'])} ({' / '.join(f'{x:.4f}' for x in r['graders_threshold'])}) | {per_seed(r['best'])} ({' / '.join(f'{x:.4f}' for x in r['best_threshold'])}) | "
                     f"{f3(mean(r['cldice_own']))} / {f3(mean(r['cldice_graders']))} | {f3(mean(r['cl_recall_graders']))} / {f3(mean(r['cl_precision_graders']))} |")
        else:
            L.append(f"| {name} | {', '.join(str(s) for s in r['seeds'])} | {per_seed(r['own'])} ({thr}) | not read again yet | {per_seed(r['marks_real'])} | - | - | {f3(mean(r['cldice_own']))} / - | - |")
    L += ["", "Against the bar (points of Dice; means over the seeds of both sides; the filter on the validation part, where its parameters were not searched; "
          "the null set and the earlier simulator on the whole development part):", ""]
    stroke = test == "octa500_3m"
    L.append("| set | minus best filter, validation part: at its threshold / at the graders' fraction | minus NULL SET: at its threshold / at the graders' fraction | "
             "minus earlier simulator: at its threshold / at the graders' fraction |" + (" minus earlier simulator's pictures with stroke labels: at its threshold / at the graders' fraction |" if stroke else "")
             + " its two trainings apart: at their thresholds / at the graders' fraction |")
    L.append("|---|---|---|---|---|" + ("---|" if stroke else ""))
    for tag in t["order"]:
        r = t["sets"][tag]
        if r is None or tag in BAR_TAGS:
            continue
        a, s = r["against"], r.get("between_seeds")
        L.append(f"| {set_words(tag)} | {pts(a['filter_validation_part_own'])} / {pts(a['filter_validation_part_graders'])} | {pts(a['null_own'])} / {pts(a['null_graders'])} | "
                 f"{pts(a['earlier_own'])} / {pts(a['earlier_graders'])} |" + (f" {pts(a['stroke_own'])} / {pts(a['stroke_graders'])} |" if stroke else "")
                 + (f" {pts(abs(s['row']))[1:]} / {pts(abs(s['graders']))[1:] if s.get('graders') is not None else '-'} |" if s else " one training |"))
    for tag in BAR_TAGS:
        r = t["sets"].get(tag)
        if r and r.get("between_seeds"):
            s = r["between_seeds"]
            L.append(f"| {set_words(tag)}: its {s['n_seeds']} trainings, the two farthest apart | | | | " + ("| " if stroke else "") + f"{pts(abs(s['row']))[1:]} / {pts(abs(s['graders']))[1:] if s.get('graders') is not None else '-'} |")
    L.append("")
    return L


def md_pair_table(pairs: dict, names: dict | None = None) -> list[str]:
    L = ["| a minus b | test | seeds a x b | marks on real images: a / b | each at its own threshold: mean (range over the pairings) | at equal marked fractions | both at the graders' fraction: mean (range) | each at its best single threshold | "
         "on the validation part of the real set alone: own thresholds / graders' fraction | two trainings of one set, the farther pair: own thresholds / graders' fraction |", "|---|---|---|---|---|---|---|---|---|---|"]
    for key, p in pairs.items():
        if p is None:
            continue

        def cell(r: str) -> str:
            v = p.get(r)
            if not v:
                return "-"
            return f"{pts(v['mean'])}" + (f" ({pts(v['min'])} to {pts(v['max'])})" if v["n"] > 1 else "")

        sp = p["largest_spread_between_two_trainings_of_one_set"]
        yard = f"{pts(sp['row'])[1:] if sp.get('row') is not None else '-'} / {pts(sp['graders'])[1:] if sp.get('graders') is not None else '-'}"
        L.append(f"| {(names or {}).get(key, '`' + p['a'] + '` minus `' + p['b'] + '`')} | {p['test']} | {len(p['seeds_a'])} x {len(p['seeds_b'])} | {per_seed(p['marks_real_a'])} / {per_seed(p['marks_real_b'])} | "
                 f"{cell('row')} | {cell('equal')} | {cell('graders')} | {cell('best')} | {cell('row_val')} / {cell('graders_val')} | {yard} |")
    L.append("")
    return L


def md_pattern(test: str, pt: dict) -> list[str]:
    L = [f"{TEST_WORDS[test.replace('_from_the_superficial_slab', '')].split(' (')[0]}, the `{pt['slab']}` sets:", "",
         "| design | seeds | Dice at its own threshold | marks on real images | Dice at the graders' fraction | at its best single threshold | its two trainings apart: own thresholds / graders' fraction |", "|---|---|---|---|---|---|---|"]
    for d in DESIGNS:
        s = pt["sets"].get(d)
        if not s:
            continue
        bs = s.get("between_seeds")
        yard = "one training" if not bs else f"{pts(abs(bs['row']))[1:]} / {pts(abs(bs['graders']))[1:] if bs.get('graders') is not None else '-'}"
        L.append(f"| {d} | {', '.join(str(x) for x in s['seeds'])} | {per_seed(s['own'])} | {per_seed(s['marks_real'])} | {per_seed(s['graders']) if 'graders' in s else '-'} | {per_seed(s['best']) if 'best' in s else '-'} | {yard} |")
    L.append("")
    for r, words in (("own", "at their own thresholds"), ("graders", "at the graders' fraction"), ("best", "at their best single thresholds")):
        rg = pt.get(f"range_between_designs_{r}")
        if rg:
            L.append(f"- Highest minus lowest design {words} (means over seeds): {pts(rg['difference'])[1:]} points ({rg['highest']} {f3(rg['means'][rg['highest']])}, {rg['lowest']} {f3(rg['means'][rg['lowest']])}).")
    sp = pt["largest_spread_between_two_trainings_of_one_set"]
    if sp.get("row") is not None:
        L.append(f"- Two trainings of one of these sets, the farthest pair: {pts(sp['row'])[1:]} points at their own thresholds"
                 + (f", {pts(sp['graders'])[1:]} at the graders' fraction, {pts(sp['equal'])[1:]} at equal marked fractions." if sp.get("graders") is not None else "."))
    L.append("")
    if pt["pairs"]:
        L += md_pair_table(pt["pairs"], {k: k.replace("__minus__", " minus ") for k in pt["pairs"]})
    return L


def md_deep(t: dict) -> list[str]:
    L = [f"### {TEST_WORDS['rose1_dvc']}", "",
         "cl-F1@3: centre lines of the marks against the graders' centre lines with a tolerance of 3 px. The label of the real images covers a ring round the avascular zone only. "
         "ROSE-1 rows: the renderer's AngioVue numbers were fitted on statistics of ROSE-1 training scans.", "",
         "| trained on | cl-F1@3 at its own threshold (threshold) | on the validation part | largest output on any real pixel | best threshold tried beyond the grid: cl-F1@3 (threshold) | at the fraction of the graders' grown lines (threshold; marks) | "
         "cl-rec@3 / cl-rec@1 / cl-prec@3 at its threshold | marks of a real image / of the labelled zone | share of its marks that lies in the labelled zone (the zone is 0.12 of an image) | marks on its own pictures (its grown label there); cl-F1@3 there |", "|---|---|---|---|---|---|---|---|---|---|"]
    flt = t["filter"]
    if flt:
        L.append(f"| best filter ({flt['method'].replace('_', ' ')}) | {f3(flt['whole'])} (optimistic on the training part) | {f3(flt['validation_part'])} | - | - | - | {f3(flt['cl_recall'])} / {f3(flt['extra'].get('cl_recall_t1'))} / {f3(flt['cl_precision'])} | "
                 f"{f3(flt['marks_real'])} / {f3(flt['extra'].get('zone_pred_fraction'))} | {f3(flt['extra'].get('share_of_marks_in_zone'))} | - |")
    for tag in t["order"]:
        r = t["sets"][tag]
        thr = f"{r['threshold']}" + (" END OF GRID" if r["threshold_at_an_end_of_the_grid"] else "")
        warn = "; ".join(w for w in r["warnings"] if "slab" in w)
        name = set_words(tag) + (f" ({warn})" if warn else "")
        if r["read_again"]:
            b, g = r["best_tried"], r["graders"]
            L.append(f"| {name} | {f3(r['own'])} ({thr}) | {f3(r['own_validation_part'])} | {f3(r['largest_output_on_real'])} | {f3(b['cl_f1'])} ({b['threshold']}) | {f3(g['cl_f1'])} ({g['threshold']:.4f}; {f3(g['pred_fraction'])}) | "
                     f"{f3(r['cl_recall'])} / {f3(r['cl_recall_t1'])} / {f3(r['cl_precision'])} | {f3(r['marks_real'])} / {f3(r['marks_in_zone'])} | {f3(r['share_of_marks_in_zone'])} | "
                     f"{f3(r['marks_own_pictures'])} ({f3(r['label_on_own_pictures'])}); {f3(r['select_score_on_its_own_validation_pictures'])} |")
        else:
            L.append(f"| {name} | {f3(r['own'])} ({thr}) | {f3(r['own_validation_part'])} | not read again yet | - | - | {f3(r['cl_recall'])} / {f3(r['cl_recall_t1'])} / {f3(r['cl_precision'])} | {f3(r['marks_real'])} / {f3(r['marks_in_zone'])} | {f3(r['share_of_marks_in_zone'])} | - |")
    L.append("")
    r2 = [tag for tag in t["order"] if tag.startswith("r2_") and t["sets"][tag]["read_again"]]
    if r2:
        ths = [x["threshold"] for x in t["sets"][r2[0]]["sweep"]]
        L += ["cl-F1@3 on the 30 real development images over the thresholds (the harness's grid is 0.05 to 0.95; the columns beyond it were not offered to the harness):", "",
              "| trained on | " + " | ".join(str(x) for x in ths if x in (0.05, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999, 0.9999)) + " |",
              "|---|" + "---|" * len([x for x in ths if x in (0.05, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999, 0.9999)])]
        for tag in t["order"]:
            r = t["sets"][tag]
            if r["read_again"]:
                L.append(f"| {set_words(tag)} | " + " | ".join(f3(x["cl_f1"]) for x in r["sweep"] if x["threshold"] in (0.05, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999, 0.9999)) + " |")
        L.append("")
    return L


WRONG_ROWS = [
    ("Dice", "dice", f3),
    ("marks of an image (the graders mark {labelled})", "marked", f3),
    ("length of the marks' centre lines over the label's", "line_marked_over_labelled", lambda x: f"{x:.2f}"),
    ("labelled centre line missed (more than 3 px from any mark)", "line_labelled_missed", f3),
    ("of the missed line: on a labelled piece of which another part was found (an end or a side branch)", "missed_line_on_a_label_piece_found_in_part", f3),
    ("labelled pieces per image; of them missed whole", ("label_pieces", "label_pieces_missed_whole"), None),
    ("label line drawn 1 to 2 px wide: found (within 1 px of a mark)", "label_line_under_3px_found", f3),
    ("label line drawn 3 to 4 px wide: found", "label_line_3_to_5px_found", f3),
    ("label line drawn 5 px and wider: found", "label_line_5px_and_more_found", f3),
    ("the label's AREA that is marked, on vessels drawn 1 to 2 px / 3 to 4 px / 5 px and wider", ("label_area_under_3px_marked", "label_area_3_to_5px_marked", "label_area_5px_and_more_marked"), None),
    ("labelled line missed in the inner / middle / outer third of the image (by distance from its centre)", ("missed_line_inner_third", "missed_line_middle_third", "missed_line_outer_third_and_corners"), None),
    ("marked centre line off the label (more than 3 px from any labelled line)", "line_marked_not_labelled", f3),
    ("of it: hanging on a marked piece that also holds a found vessel", "surplus_lines_hanging_on_a_found_vessel", f3),
    ("marked line off the label in the inner / middle / outer third", ("surplus_line_inner_third", "surplus_line_middle_third", "surplus_line_outer_third_and_corners"), None),
    ("marked pieces per image; of them touching no labelled vessel", ("marked_components", "marked_components_alone"), None),
    ("label pixels not marked; of them within 2 px of a mark (a vessel drawn narrower, or the pixels beside an end)", ("missing_share_of_label", "missing_within_2px_of_mark"), None),
    ("marked pixels outside the label; of them within 2 px of the label", ("surplus_share_of_marks", "surplus_within_2px_of_label"), None),
    ("stroke (area over centre-line length), px: marks / label", ("stroke_marked_px", "stroke_labelled_px"), None),
    ("grey of the picture, SDs above its mean: on found / missed / surplus centre line / background", ("grey_found_line", "grey_missed_line", "grey_surplus_line", "grey_background"), None),
    ("label pixels not marked with an output under 0.01", "missing_label_output_under_0.01", f3),
]


def md_wrong(doc: dict) -> list[str]:
    """One pair of columns per set (its own thresholds; the graders' fraction): means over the images and over the trainings of the set.
    The numbers of every single network are in out/wrong.json."""
    w = doc.get("wrong")
    if not w or not w.get("networks"):
        return []
    tags = [t for t in w["tags"] if any(n["tag"] == t for n in w["networks"].values())]

    def nets(tag: str) -> list[dict]:
        return [n for n in w["networks"].values() if n["tag"] == tag]

    def val(tag: str, point: str, key: str):
        return mean([n[point][key] for n in nets(tag) if key in n[point]])

    def thr(tag: str, key: str) -> str:
        return " / ".join(str(n[key]) if key == "threshold_own" else format(n[key], ".4f") for n in nets(tag))

    head = " | ".join(f"`{t}` (seed {', '.join(str(n['seed']) for n in nets(t))}), {words}" for t in tags for words in ("own thresholds", "at the graders' fraction"))
    L = ["| on the 150 real development images of OCTA-500; means over the images and over the trainings of a set | " + head + " |", "|---|" + "---|" * (2 * len(tags))]
    L.append("| threshold | " + " | ".join(f"{thr(t, 'threshold_own')} | {thr(t, 'threshold_graders')}" for t in tags) + " |")
    for words, key, fmt in WRONG_ROWS:
        cells = []
        for t in tags:
            for point in ("own", "graders"):
                if isinstance(key, tuple):
                    vals = [val(t, point, x) for x in key]
                    cells.append("-" if any(v is None for v in vals) else " / ".join((f"{v:.1f}" if v >= 10 else f"{v:.2f}") for v in vals))
                else:
                    v = val(t, point, key)
                    cells.append("-" if v is None else fmt(v))
        first = nets(tags[0])[0]["own"]
        L.append(f"| {words.format(labelled=f3(first['labelled']))} | " + " | ".join(cells) + " |")
    L.append("")
    return L


def fill(text: str, doc: dict) -> str:
    """Placeholders [[expression|format]]: the expression is evaluated on the results document R (and the helpers)."""
    out, pos = [], 0
    def m(test: str, tag: str, key: str) -> float:
        """The mean over the seeds of one reading of a set on a test (KeyError where it is not there yet)."""
        return mean(doc["tests"][test]["sets"][tag][key])

    def have(test: str, tags, key: str = "own") -> list[str]:
        return [t for t in tags if doc["tests"][test]["sets"].get(t) and key in doc["tests"][test]["sets"][t]]

    def lo(test: str, tags, key: str) -> float:
        return min(m(test, t, key) for t in have(test, tags, key))

    def hi(test: str, tags, key: str) -> float:
        return max(m(test, t, key) for t in have(test, tags, key))

    def a_lo(test: str, tags, key: str) -> float:
        return min(doc["tests"][test]["sets"][t]["against"][key] for t in have(test, tags, "against") if doc["tests"][test]["sets"][t]["against"].get(key) is not None)

    def a_hi(test: str, tags, key: str) -> float:
        return max(doc["tests"][test]["sets"][t]["against"][key] for t in have(test, tags, "against") if doc["tests"][test]["sets"][t]["against"].get(key) is not None)

    def wm(i: int, point: str, key: str) -> float:
        """What the networks get wrong: the mean over the seeds of the i-th set of out/wrong.json (0: the best inner set, 1: the worst)."""
        tag = doc["wrong"]["tags"][i]
        return mean([n[point][key] for n in doc["wrong"]["networks"].values() if n["tag"] == tag])

    def wtag(i: int) -> str:
        return doc["wrong"]["tags"][i]

    def q5(a: str, b: str, test: str, reading: str, stat: str = "mean") -> float:
        """Q5: round 2 set a minus pilot set b on a test, by one reading (a KeyError or TypeError where the pair is not there yet)."""
        return doc["questions"]["Q5_renderer"]["pairs"][f"r2_units_{a}__minus__pilot_units_{b}__{test}"][reading][stat]

    def r2(test: str) -> list[str]:
        return [t for t in doc["tests"][test]["order"] if t.startswith("r2_")]

    def dv(key: str, sub: str | None = None) -> list:
        """The four deep sets of round 2 on ROSE-1 deep: one entry of the table per set that has it."""
        rows = [doc["tests"]["rose1_dvc"]["sets"][f"r2_{d}_loss_dvc"] for d in DESIGNS if f"r2_{d}_loss_dvc" in doc["tests"]["rose1_dvc"]["sets"]]
        return [r[key] if sub is None else r[key][sub] for r in rows if key in r]

    env = {"DV": dv, "R2": r2, "Q5": q5, "WM": wm, "WTAG": wtag, "R": doc, "mean": mean, "f3": f3, "pts": pts, "abs": abs, "max": max, "min": min, "len": len, "per_seed": per_seed, "sorted": sorted, "sum": sum, "round": round,
           "apart": apart, "Q": doc["questions"], "T": lambda test, tag: doc["tests"][test]["sets"][tag], "F": lambda test: doc["tests"][test]["filter"],
           "W": lambda key, point: doc["wrong"]["networks"][key][point], "WS": lambda key, point: doc["wrong_slab"]["networks"][key][point], "str": str, "all": all, "any": any, "list": list, "range": range,
           "m": m, "have": have, "lo": lo, "hi": hi, "a_lo": a_lo, "a_hi": a_hi, "D": doc["tests"]["rose1_dvc"]["sets"], "P": doc.get("progress", {}),
           "INNER": [f"r2_{d}_loss_inner" for d in DESIGNS], "SVC": [f"r2_{d}_loss_svc" for d in DESIGNS], "DVC": [f"r2_{d}_loss_dvc" for d in DESIGNS],
           "ALL_INNER": [f"r2_{d}_all_inner" for d in ("units", "sprouts")], "ALL_SVC": [f"r2_{d}_all_svc" for d in ("units", "sprouts")],
           "LARGE2": [f"r2_{d}_loss_inner_large2" for d in ("units", "sprouts")], "isinstance": isinstance, "float": float, "int": int, "set": set, "dict": dict, "zip": zip}
    while True:
        i = text.find("[[", pos)
        if i < 0:
            out.append(text[pos:])
            break
        j = text.index("]]", i)
        while text[i + 2:j].count("[") != text[i + 2:j].count("]"):  # an expression may end with a bracket of its own
            j = text.index("]]", j + 1)
        expr, _, fmt = text[i + 2:j].rpartition("|")
        if not expr:
            expr, fmt = fmt, ""
        try:
            value = eval(expr, {"__builtins__": {}, **env})  # noqa: S307  (this task's own template, this task's own document)
            out.append(text[pos:i] + (format(value, fmt) if fmt else str(value)))
        except Exception as exc:  # a placeholder whose records are not there yet
            out.append(text[pos:i] + f"(not there yet: {type(exc).__name__})")
        pos = j + 2
    return "".join(out)


def structured(doc: dict) -> dict:
    """The answers in the shape that the coordinator's script reads: code/prose/structured.md with its placeholders
    filled from this document. Lines: `@@question TEXT`, `@@carried yes|in sign only|no|not run`, then `@@answer` and
    `@@size` with their paragraphs; `@@not_run` with one item per line that begins with `- `; `@@verdict`."""
    out: dict = {"results_path": str(HERE / "results.md"), "table": doc["table"], "questions": [], "not_run": [], "verdict": ""}
    p = PROSE / "structured.md"
    if not p.exists():
        return out
    cur: dict | None = None
    key = None
    for line in fill(p.read_text(), doc).splitlines():
        t = line.strip()
        if t.startswith("@@question "):
            cur = {"question": t[len("@@question "):].strip(), "answer": "", "size_and_spread": "", "carried_by_the_evidence": "not run"}
            out["questions"].append(cur)
            key = None
        elif t.startswith("@@carried ") and cur is not None:
            cur["carried_by_the_evidence"] = t[len("@@carried "):].strip()
        elif t in ("@@answer", "@@size", "@@not_run", "@@verdict"):
            key = t[2:]
        elif t.startswith("@@") or key is None:
            continue
        elif key == "answer" and cur is not None:
            cur["answer"] += " " + t
        elif key == "size" and cur is not None:
            cur["size_and_spread"] += " " + t
        elif key == "not_run":
            if t.startswith("- "):
                out["not_run"].append(t[2:].strip())
            elif t and out["not_run"]:
                out["not_run"][-1] += " " + t
        elif key == "verdict":
            out["verdict"] += " " + t
    for q in out["questions"]:
        q["answer"], q["size_and_spread"] = " ".join(q["answer"].split()), " ".join(q["size_and_spread"].split())
    out["verdict"] = " ".join(out["verdict"].split())
    return out


def md_answer(doc: dict, i: int) -> list[str]:
    qs = doc.get("structured", {}).get("questions", [])
    if i >= len(qs) or not qs[i]["answer"]:
        return []
    q = qs[i]
    return [f"**Answer.** {q['answer']}", "", f"**Size, and the spread between seeds beside it.** {q['size_and_spread']}", "",
            f"**Carried by the evidence:** {q['carried_by_the_evidence']}.", ""]


def prose(name: str, doc: dict, missing: str = "") -> list[str]:
    p = PROSE / f"{name}.md"
    if not p.exists():
        return [missing, ""] if missing else []
    return [fill(p.read_text().rstrip("\n"), doc), ""]


def write_md(doc: dict) -> str:
    qs = doc["queue"]
    L = ["# Pre-training test of the round 2 designs on the development parts", "",
         f"Written {doc['written']} by `code/report.py` from the harness's run records (`eval/runs_dev/`) and from the readings of the saved networks (`out/rescore/`). "
         f"{qs['trainings_with_a_record']} of {qs['trainings_planned']} planned trainings have a record"
         + (f"; {qs['read_again']} of them have been read again from their weights" if qs["read_again"] != qs["trainings_with_a_record"] else ", and every one has been read again from its weights") + ". "
         "Development mode only: every score is on real training and validation parts; no test image was read and no few-label run exists. "
         "Every table, and every number of this test in the text, is written from `results.json`, not typed; numbers quoted from other documents (the pilot and its verification, the README of the sets, the protocol) "
         "are typed and say where they come from. Trail of the work: `log.md`. A \"point\" is 0.01 of a score.", ""]
    st = doc.get("structured", {})
    if st.get("verdict"):
        L += ["## In short", ""]
        for part in re.split(r"\s(?=\(\d\)\s)", st["verdict"]):  # the verdict is one paragraph for the coordinator's script; here its numbered points stand apart
            L += [part, ""]
    L += prose("in_short", doc, "" if st.get("verdict") else "(The answers are written when the queue has ended; the tables below are current.)")
    L += prose("what_was_run", doc)
    L += ["## Tables: every set beside the bar", ""]
    L += prose("how_to_read", doc)
    for test in MASK_TESTS:
        L += md_test_table(test, doc["tests"][test])
        L += prose(f"table_{test}", doc)
    L += md_deep(doc["tests"]["rose1_dvc"])
    L += prose("table_rose1_dvc", doc)
    if doc["yardstick"]:
        L += ["### The yardstick: what two trainings of ONE set differ by", "",
              "The distance between two trainings of a set by each reading, in points of Dice, without its sign (for a set with three trainings: the pair farthest apart by that reading).", "",
              "| set | test | seeds | marks on real images | each at its own threshold | at equal marked fractions | both at the graders' fraction | each at its best single threshold |", "|---|---|---|---|---|---|---|---|"]
        for y in doc["yardstick"]:
            L.append(f"| {set_words(y['tag'])} | {y['test']} | {', '.join(str(s) for s in y['seeds'])} | {per_seed(y['marks_real'])} | {apart(y['row'])} | {apart(y.get('equal'))} | {apart(y.get('graders'))} | {apart(y.get('best'))} |")
        L.append("")
        L += prose("yardstick", doc)
    q = doc["questions"]
    L += ["## The six questions", ""]
    L += ["### Q1. The slab: the slab of both against the superficial slab, on OCTA-500", ""]
    L += md_pair_table({**q["Q1_slab"]["pairs"], **{"form all, " + k: v for k, v in q["Q1_slab"]["extra_form_all"].items()}})
    L += prose("q1", doc)
    L += prose("q1_answer", doc)
    L += md_answer(doc, 0)
    L += ["### Q2. The pattern: the four sources, form \"loss\"", ""]
    for test, pt in q["Q2_pattern"]["tests"].items():
        L += md_pattern(test, pt)
    L += prose("q2", doc)
    L += prose("q2_answer", doc)
    L += md_answer(doc, 1)
    L += ["### Q3. The form: every capillary against the stand-in loss", ""]
    L += md_pair_table(q["Q3_form"]["pairs"])
    L += prose("q3", doc)
    L += prose("q3_answer", doc)
    L += md_answer(doc, 2)
    L += ["### Q4. The label: the second large-vessel rule against the pilot's", ""]
    L += md_pair_table(q["Q4_label"]["pairs"])
    L += prose("q4", doc)
    L += prose("q4_answer", doc)
    L += md_answer(doc, 3)
    L += ["### Q5. The renderer: round 1 units through this renderer against the pilot's two instruments", ""]
    L += md_pair_table(q["Q5_renderer"]["pairs"])
    L += prose("q5", doc)
    L += prose("q5_answer", doc)
    L += md_answer(doc, 4)
    L += ["### Q6. The deep slab", "", "The table of ROSE-1 deep above is the evidence.", ""]
    L += prose("q6", doc)
    L += prose("q6_answer", doc)
    L += md_answer(doc, 5)
    if doc.get("wrong"):
        L += ["## What the networks get wrong on real images", ""]
        L += prose("wrong_head", doc)
        L += md_wrong(doc)
        L += prose("wrong", doc)
    if st.get("not_run"):
        L += ["## What was not run, and why", ""] + [f"- {x}" for x in st["not_run"]] + [""]
    L += prose("not_run", doc)
    L += prose("problems", doc)
    L += prose("files", doc)
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE), help="the folder that gets results.json and results.md (a trial run of the report writes elsewhere)")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    doc = build()
    doc["structured"] = structured(doc)
    tmp = out / "results.json.tmp"
    tmp.write_text(json.dumps(doc, indent=1))
    tmp.replace(out / "results.json")
    tmp = out / "results.md.tmp"
    tmp.write_text(write_md(doc))
    tmp.replace(out / "results.md")
    qs = doc["queue"]
    print(f"{doc['written']}: results.json and results.md written; {qs['trainings_with_a_record']} of {qs['trainings_planned']} trainings have a record, {qs['read_again']} read again")
    return 0


if __name__ == "__main__":
    sys.exit(main())
