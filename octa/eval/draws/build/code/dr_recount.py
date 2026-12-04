"""A THIRD COMPUTATION, by the second builder of this stage, of what the addendum (section 4) asks of the records. No PyTorch.

    python -I -B dr_recount.py            writes ../recount.json and says where it differs from ../results.json
    (with DRAWS_ROOT in the environment: the same on a root of made-up records, for dr_recount_planted.py)

Why it is here. The first builder wrote the table maker (dr_tables.py) and the second computation (dr_check.py) and was
cut at 13:54 UTC on 4 December. The second builder finishes the stage from tables it did not write, so it computed
them once more from the TEXT of the addendum, not from either file: plain dictionaries of the per-image scores, the
`statistics` module, scipy for the Welch test. It imports nothing of this folder. It changes no rule and makes no word
of its own: it says where its numbers and words are not those of results.json.

It also holds what the marks of 4.2 would be if the mark NEAR asked for conditions (2) and (3) alone, without the sign
of the mean that dr_tables.py and dr_check.py both add (`near_without_the_sign`), so that the answer can say whether
that reading of the sentence changes a mark.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import re
import statistics
import sys
import time
from pathlib import Path

from scipy import stats

sys.dont_write_bytecode = True
REAL_ROOT = Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("DRAWS_ROOT", str(REAL_ROOT))).resolve()  # a root of made-up records for dr_recount_planted.py; the real folder otherwise
TEST = "octa500_3m"
RATES = {"fast": 0.002, "slow": 0.0003}
KS = (1, 5, 20)
DRAWS = (0, 1, 2)
DIFFER, NOTHING = "the draws differ", "no difference that can be read"


def plan_of_the_addendum() -> tuple[dict, str]:
    raw = (ROOT / "addendum.md").read_bytes()
    found = re.search(r"<!-- PLAN-JSON-BEGIN -->\s*```json\s*(\{.*\})\s*```\s*<!-- PLAN-JSON-END -->", raw.decode(), flags=re.S)
    assert found, "no plan block in the addendum"
    return json.loads(found.group(1)), hashlib.sha256(raw).hexdigest()


def read_records(plan: dict, sha: str) -> tuple[dict, dict, dict, list[str]]:
    """({(rate, k, draw, start): ten Dice values} on the harness grid, the same on the wider grid, {start: ten values with no label}, names left out)."""
    grid, wide, zero, left = {}, {}, {}, []
    val = plan["scored_ids"][TEST]
    for path in sorted((ROOT / "runs").glob("draws__*.json")):
        rec = json.loads(path.read_text())
        if rec.get("addendum_sha256") != sha:
            left.append(path.name)
            continue
        ids = [row["sid"] for row in rec["per_image"]]
        assert ids == val, path.name
        if rec["stage"] == "zero_shot_draws":
            start = plan["starts"][TEST][rec["init"]]
            assert rec["threshold"] == start["zero_threshold"] and rec["init_weights"]["sha256"] == start["sha256"], path.name
            zero[rec["init"]] = [row["dice"] for row in rec["per_image"]]
            continue
        assert rec["stage"] == "few_labels_draws", path.name
        rate, k, draw, start = rec["variant"], rec["k"], rec["draw"], rec["init"]
        assert path.stem == f"draws__{rate}__{TEST}__unet__k{k}__d{draw}__{start}", path.name
        assert rec["lr"] == RATES[rate] and rec["steps"] == plan["steps"][str(k)] and rec["seed"] == 100 + draw and rec["batch"] == 4 and rec["crop"] == 64, path.name
        assert rec["train_ids"] == plan["draw_ids"][TEST][str(k)][draw] and rec["scored_ids"] == val and not set(rec["train_ids"]) & set(val), path.name
        assert rec["fine_tuned_weights_kept"] is False, path.name
        if start == "scratch":
            assert rec["init_weights"] is None, path.name
        else:
            assert rec["init_weights"]["sha256"] == plan["starts"][TEST][start]["sha256"], path.name
        assert [row["sid"] for row in rec["wider_grid"]["per_image"]] == val, path.name
        grid[(rate, k, draw, start)] = [row["dice"] for row in rec["per_image"]]
        wide[(rate, k, draw, start)] = [row["dice"] for row in rec["wider_grid"]["per_image"]]
    return grid, wide, zero, left


def avg(values: list[float], without: int | None = None) -> float:
    return statistics.fmean(v for i, v in enumerate(values) if i != without)


def one_sign(values: list[float]) -> bool:
    return min(values) > 0 or max(values) < 0


def word(per_draw: list[float], big_w: float, floor: float) -> str:
    d = statistics.fmean(per_draw)
    return DIFFER if one_sign(per_draw) and abs(d) > big_w and not abs(d) < floor else NOTHING


def first_tests_word(d: list[float], dw: list[float], floor: float) -> str:
    """Rules 1 to 4 of the first addendum for one start against scratch: one sign, mean above the spread, not under the floor, the wider grid the same."""
    def on(x: list[float]) -> str:
        m = statistics.fmean(x)
        if one_sign(x) and abs(m) > statistics.stdev(x) and not abs(m) < floor:
            return "up" if m > 0 else "down"
        return "nothing"
    return on(d) if on(d) == on(dw) else "nothing"


def cell(scores: dict, wide_scores: dict, plan: dict, rate: str, k: int) -> dict:
    floor = plan["floors"][TEST]
    sets = plan["sets"][TEST]
    there = lambda start: all((rate, k, d, start) in scores for d in DRAWS)  # noqa: E731
    if not all(there(s) for s in sets["U"][:2] + sets["null"][:2]):
        return {"reading": None, "records": sum(1 for key in scores if key[0] == rate and key[1] == k)}
    three = there(sets["U"][2]) and there(sets["null"][2])
    u, n = (sets["U"], sets["null"]) if three else (sets["U"][:2], sets["null"][:2])

    def s_of(table: dict, start: str, d: int, without: int | None = None) -> float:
        return avg(table[(rate, k, d, start)], without)

    def m_of(table: dict, members: list[str], d: int, without: int | None = None) -> float:
        return statistics.fmean(s_of(table, m, d, without) for m in members)

    def reading(table: dict, um: list[str], nm: list[str]) -> dict:
        per_draw = [m_of(table, nm, d) - m_of(table, um, d) for d in DRAWS]
        pairs = {}
        for members in (um, nm):
            for a, b in itertools.combinations(members, 2):
                pairs[f"{a} minus {b}"] = statistics.fmean(s_of(table, a, d) - s_of(table, b, d) for d in DRAWS)
        big_w = max(abs(x) for x in pairs.values())
        loo = [statistics.fmean(m_of(table, nm, d, i) - m_of(table, um, d, i) for d in DRAWS) for i in range(10)]
        return {"per_draw": per_draw, "mean": statistics.fmean(per_draw), "sd": statistics.stdev(per_draw), "W": big_w, "within": pairs,
                "W_pair": max(pairs, key=lambda key: abs(pairs[key])), "without_one_image": loo, "range_without_one_image": [min(loo), max(loo)],
                "word": word(per_draw, big_w, floor),
                "singles": {f"{a} minus {b}": statistics.fmean(s_of(table, a, d) - s_of(table, b, d) for d in DRAWS) for a in nm for b in um},
                "singles_per_draw": {f"{a} minus {b}": [s_of(table, a, d) - s_of(table, b, d) for d in DRAWS] for a in nm for b in um}}

    out: dict = {"reading": "made", "trainings_each": len(u), "harness_grid": reading(scores, u, n), "wider_grid": reading(wide_scores, u, n)}
    h = out["harness_grid"]
    sign = 1 if h["mean"] > 0 else -1
    passes = [abs(x) > h["W"] and not abs(x) < floor and x * sign > 0 for x in h["without_one_image"]]
    passes_without_sign = [abs(x) > h["W"] and not abs(x) < floor for x in h["without_one_image"]]
    out["marks"] = ((["OTHER WORD ON THE WIDER GRID"] if out["wider_grid"]["word"] != h["word"] else [])
                    + (["THIN"] if h["word"] == DIFFER and not all(passes) else [])
                    + (["NEAR"] if h["word"] == NOTHING and one_sign(h["per_draw"]) and any(passes) else []))
    out["near_without_the_sign"] = h["word"] == NOTHING and one_sign(h["per_draw"]) and any(passes_without_sign)
    if three:
        two = reading(scores, sets["U"][:2], sets["null"][:2])
        out["with_s0_and_s1_alone"] = {key: two[key] for key in ("per_draw", "mean", "W", "word")}
        means_u = [statistics.fmean(s_of(scores, m, d) for d in DRAWS) for m in u]
        means_n = [statistics.fmean(s_of(scores, m, d) for d in DRAWS) for m in n]
        if statistics.variance(means_n) + statistics.variance(means_u) == 0.0:  # made-up records without noise: no test can be made, and dr_tables.py gives none
            out["welch"] = None
        else:
            t = stats.ttest_ind(means_n, means_u, equal_var=False)
            out["welch"] = {"t": float(t.statistic), "df": float(t.df), "p_two_sided": float(t.pvalue)}
    out["seed_by_seed"] = {f"{a} minus {b}": statistics.fmean(s_of(scores, a, d) - s_of(scores, b, d) for d in DRAWS) for a, b in zip(n, u)}
    out["seed_by_seed_mean"] = statistics.fmean(out["seed_by_seed"].values())
    out["rough_count"] = max(1, math.ceil(4 * h["mean"] ** 2 / floor ** 2 - 1e-12))
    if there("scratch"):
        vs = {}
        for start in plan["inits"][TEST][1:]:
            if there(start):
                d = [s_of(scores, start, x) - s_of(scores, "scratch", x) for x in DRAWS]
                dw = [s_of(wide_scores, start, x) - s_of(wide_scores, "scratch", x) for x in DRAWS]
                vs[start] = {"per_draw": d, "mean": statistics.fmean(d), "sd": statistics.stdev(d), "reading": first_tests_word(d, dw, floor)}
        out["against_scratch"] = vs
        out["scratch_mean"] = statistics.fmean(s_of(scores, "scratch", d) for d in DRAWS)
        sr = {}
        for name, members in (("U", u), ("null", n), ("earlier", [m for m in sets["earlier"] if there(m)])):
            if members:
                words = sorted({vs[m]["reading"] for m in members})
                gains = [m_of(scores, members, d) - s_of(scores, "scratch", d) for d in DRAWS]
                sr[name] = {"reading": words[0] if len(words) == 1 else "the trainings differ", "gain": statistics.fmean(gains), "gain_per_draw": gains}
        out["set_against_scratch"] = sr
        out["hangs_on_the_draw"] = sr["U"]["reading"] != sr["null"]["reading"]
    e = [m for m in sets["earlier"] if there(m)]
    if len(e) == 2:
        eu = [m_of(scores, e, d) - m_of(scores, u, d) for d in DRAWS]
        en = [m_of(scores, e, d) - m_of(scores, n, d) for d in DRAWS]
        loo_u = [statistics.fmean(m_of(scores, e, d, i) - m_of(scores, u, d, i) for d in DRAWS) for i in range(10)]
        loo_n = [statistics.fmean(m_of(scores, e, d, i) - m_of(scores, n, d, i) for d in DRAWS) for i in range(10)]
        out["earlier"] = {"minus_U_per_draw": eu, "minus_U": statistics.fmean(eu), "minus_null_per_draw": en, "minus_null": statistics.fmean(en),
                          "minus_U_range_without_one_image": [min(loo_u), max(loo_u)], "minus_null_range_without_one_image": [min(loo_n), max(loo_n)],
                          "within": statistics.fmean(s_of(scores, e[0], d) - s_of(scores, e[1], d) for d in DRAWS)}
    return out


def after(cells: dict, k: int) -> str:
    a, b = cells[f"fast|{k}"], cells[f"slow|{k}"]
    if a["reading"] is None or b["reading"] is None:
        return "no reading"
    wa, wb = a["harness_grid"]["word"], b["harness_grid"]["word"]
    labels = f"{k} label{'s' if k > 1 else ''}"
    if wa == DIFFER and wb == DIFFER and (a["harness_grid"]["mean"] > 0) == (b["harness_grid"]["mean"] > 0):
        return f"the draws differ after {labels}"
    if wa == NOTHING and wb == NOTHING:
        return f"no difference that can be read after {labels}"
    return "it depends on the rate"


def no_label(zero: dict, plan: dict) -> dict | None:
    sets = plan["sets"][TEST]
    if not all(m in zero for members in sets.values() for m in members):
        return None
    m_of = lambda members, without=None: statistics.fmean(avg(zero[m], without) for m in members)  # noqa: E731
    u, n, e = sets["U"], sets["null"], sets["earlier"]
    within = {f"{a} minus {b}": avg(zero[a]) - avg(zero[b]) for members in (u, n) for a, b in itertools.combinations(members, 2)}
    loo = [m_of(n, i) - m_of(u, i) for i in range(10)]
    return {"dice": {m: avg(zero[m]) for m in zero}, "D_0": m_of(n) - m_of(u), "W_0": max(abs(x) for x in within.values()), "range_without_one_image": [min(loo), max(loo)],
            "singles": {f"{a} minus {b}": avg(zero[a]) - avg(zero[b]) for a in n for b in u},
            "earlier_minus_U": m_of(e) - m_of(u), "earlier_minus_null": m_of(e) - m_of(n), "earlier_within": avg(zero[e[0]]) - avg(zero[e[1]])}


def differences(mine: dict, theirs: dict) -> list[str]:
    """Where this computation and results.json (dr_tables.py) differ: numbers to 1e-12, words and marks exactly."""
    bad: list[str] = []

    def same(what: str, a, b, tol: float = 1e-12) -> None:  # noqa: ANN001
        if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
            if len(a) != len(b):
                bad.append(f"{what}: {a!r} here, {b!r} in results.json")
                return
            for i, (x, y) in enumerate(zip(a, b)):
                same(f"{what}[{i}]", x, y, tol)
        elif isinstance(a, float) or isinstance(b, float):
            if a is None or b is None or abs(a - b) > tol:
                bad.append(f"{what}: {a!r} here, {b!r} in results.json")
        elif a != b:
            bad.append(f"{what}: {a!r} here, {b!r} in results.json")

    for key, m in mine["cells"].items():
        t = theirs["cells"][key]
        r = t.get("reading")
        if m["reading"] is None:
            same(f"{key} has no reading", None, r)
            continue
        if not r:
            bad.append(f"{key}: a reading here, none in results.json")
            continue
        h = m["harness_grid"]
        same(f"{key} trainings each", m["trainings_each"], r["trainings_each"])
        for name in ("per_draw", "mean", "sd", "W", "W_pair", "without_one_image", "range_without_one_image", "word"):
            same(f"{key} {name}", h[name], r[name])
        for name in ("per_draw", "mean", "sd", "W", "word"):
            same(f"{key} wider grid {name}", m["wider_grid"][name], r["wider_grid"][name])
        same(f"{key} marks", m["marks"], r["marks"])
        same(f"{key} pairs within", sorted(h["within"]), sorted(x["pair"] for x in r["within"]))
        for x in r["within"]:
            same(f"{key} within {x['pair']}", h["within"][x["pair"]], x["mean"])
        same(f"{key} singles", sorted(h["singles"]), sorted(r["singles"]))
        for pair, x in r["singles"].items():
            same(f"{key} single {pair}", h["singles"][pair], x["mean"])
            same(f"{key} single {pair} per draw", h["singles_per_draw"][pair], x["per_draw"])
        for pair, x in t["seed_by_seed"]["pairs"].items():
            same(f"{key} seed by seed {pair}", m["seed_by_seed"][pair], x["mean"])
        same(f"{key} seed by seed mean", m["seed_by_seed_mean"], t["seed_by_seed"]["mean"])
        same(f"{key} rough count", m["rough_count"], t["rough_count_of_draws_for_the_floor"])
        if "with_s0_and_s1_alone" in m:
            for name in ("per_draw", "mean", "W", "word"):
                same(f"{key} with s0 and s1 alone {name}", m["with_s0_and_s1_alone"][name], t["with_s0_and_s1_alone"][name])
            if m["welch"] is None or t["welch"] is None:
                same(f"{key} welch", m["welch"], t["welch"])
            else:
                for name in ("t", "df", "p_two_sided"):
                    same(f"{key} welch {name}", m["welch"][name], t["welch"][name], tol=1e-6 * max(1.0, abs(m["welch"][name])))
        else:
            same(f"{key} no third training", None, t.get("with_s0_and_s1_alone"))
            same(f"{key} no welch", None, t.get("welch"))
        for start, x in m.get("against_scratch", {}).items():
            for name in ("per_draw", "mean", "sd", "reading"):
                same(f"{key} {start} against scratch {name}", x[name], t["against_scratch"][start][name])
        same(f"{key} starts read against scratch", sorted(m.get("against_scratch", {})), sorted(t.get("against_scratch", {})))
        for name, x in m.get("set_against_scratch", {}).items():
            same(f"{key} set {name} reading", x["reading"], t["set_against_scratch"][name]["reading"])
            same(f"{key} set {name} gain", x["gain"], t["set_against_scratch"][name]["gain"])
            same(f"{key} set {name} gain per draw", x["gain_per_draw"], t["set_against_scratch"][name]["gain_per_draw"])
        same(f"{key} sets read against scratch", sorted(m.get("set_against_scratch", {})), sorted(t.get("set_against_scratch", {})))
        if "hangs_on_the_draw" in m:
            same(f"{key} hangs on the draw", m["hangs_on_the_draw"], t["reading_against_scratch_hangs_on_the_draw"])
            same(f"{key} scratch", m["scratch_mean"], t["scores"]["scratch"]["mean"])
        if "earlier" in m:
            e = t["earlier"]
            same(f"{key} earlier minus U", m["earlier"]["minus_U"], e["minus_U"]["mean"])
            same(f"{key} earlier minus U per draw", m["earlier"]["minus_U_per_draw"], e["minus_U"]["per_draw"])
            same(f"{key} earlier minus U without one image", m["earlier"]["minus_U_range_without_one_image"], e["minus_U"]["range_without_one_image"])
            same(f"{key} earlier minus null", m["earlier"]["minus_null"], e["minus_null"]["mean"])
            same(f"{key} earlier minus null per draw", m["earlier"]["minus_null_per_draw"], e["minus_null"]["per_draw"])
            same(f"{key} earlier minus null without one image", m["earlier"]["minus_null_range_without_one_image"], e["minus_null"]["range_without_one_image"])
            same(f"{key} earlier within", m["earlier"]["within"], e["within"][0]["mean"])
        else:
            same(f"{key} no earlier", None, t.get("earlier"))
        if mine["zero"] is not None:
            same(f"{key} share left", h["mean"] / mine["zero"]["D_0"], t["share_of_the_difference_with_no_label"])
    for k, w in mine["after_k"].items():
        same(f"after {k} labels", w, theirs["after_k"][k]["word"])
    z, tz = mine["zero"], theirs["zero_label"]
    if z is None:
        same("no label: none", None, tz)
    else:
        same("no label: D_0", z["D_0"], tz["null_minus_U"]["mean"])
        same("no label: W_0", z["W_0"], tz["W_0"])
        same("no label: range", z["range_without_one_image"], tz["null_minus_U"]["range_without_one_image"])
        for pair, x in tz["null_minus_U"]["singles"].items():
            same(f"no label: {pair}", z["singles"][pair], x)
        for m, x in tz["dice"].items():
            same(f"no label: {m}", z["dice"][m], x)
        same("no label: earlier minus U", z["earlier_minus_U"], tz["earlier_minus_U"]["mean"])
        same("no label: earlier minus null", z["earlier_minus_null"], tz["earlier_minus_null"]["mean"])
        same("no label: earlier within", z["earlier_within"], tz["earlier_within"])
    same("trainings with a record", mine["trainings_with_a_record"], theirs["trainings_with_a_record"])
    same("records left out", len(mine["left_out"]), len(theirs["problems"]))
    return bad


def main() -> int:
    plan, sha = plan_of_the_addendum()
    scores, wide_scores, zero, left = read_records(plan, sha)
    cells = {f"{rate}|{k}": cell(scores, wide_scores, plan, rate, k) for rate in RATES for k in KS}
    doc = {"written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "addendum_sha256": sha, "trainings_with_a_record": len(scores), "readings_with_no_label": len(zero),
           "left_out": left, "cells": cells, "after_k": {str(k): after(cells, k) for k in KS}, "zero": no_label(zero, plan)}
    results = ROOT / "results.json"
    theirs = json.loads(results.read_text()) if results.exists() else None
    bad = ["no results.json to compare with"] if theirs is None else differences(doc, theirs)
    doc["results_json_written_utc"] = None if theirs is None else theirs.get("written_utc")
    doc["differences_to_results_json"] = bad
    (ROOT / "recount.json").write_text(json.dumps(doc, indent=1))
    made = sum(1 for c in cells.values() if c["reading"] == "made")
    print(f"{doc['written_utc']} third computation (dr_recount.py): {len(scores)} trainings, {len(zero)} readings with no label, {made} of 6 cells read; "
          + ("THE SAME as results.json in every number and word compared" if not bad else f"{len(bad)} DIFFERENCES to results.json:"))
    for line in bad[:60]:
        print("   ", line)
    for key, c in cells.items():
        if c["reading"] == "made":
            h = c["harness_grid"]
            print(f"    {key}: D {h['mean']:+.4f} ({', '.join(f'{x:+.4f}' for x in h['per_draw'])}), W {h['W']:.4f} ({h['W_pair']}), without one image "
                  f"{h['range_without_one_image'][0]:+.4f} to {h['range_without_one_image'][1]:+.4f}: {h['word']} {c['marks']}; {c['trainings_each']} trainings each; "
                  f"NEAR without the sign: {c['near_without_the_sign']}")
    for k, w in doc["after_k"].items():
        print(f"    after {k}: {w}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
