"""The SECOND COMPUTATION of the tables of the experiment on two draws: separate code, from the records as plain JSON. No PyTorch.

    python -I -B dr_check.py            writes ../check.json and says where it differs from ../results.json
    (--no-first-test, with DRAWS_ROOT: for the planted tests of the tables, whose records are made up)

It imports nothing of this folder's other files (not fd_plan, not dr_tables, not the first test's fd_tables): the plan
block is cut out of the addendum by hand, the scores are put into arrays [start, draw of the labelled images, image],
and the rule of the addendum (section 4) is written a second time with array arithmetic. The p of the Welch test is
a numerical integral of the t density, not the incomplete beta function of dr_tables.py.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
REAL_ROOT = Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("DRAWS_ROOT", str(REAL_ROOT))).resolve()  # the planted tests of the tables have a root of their own
RUNS, ADDENDUM = ROOT / "runs", ROOT / "addendum.md"
EVAL = REAL_ROOT.parent.parent
TEST = "octa500_3m"
RATE = {"fast": 0.002, "slow": 0.0003}
KS = (1, 5, 20)
TOL = 1e-12


def the_plan() -> tuple[dict, str]:
    raw = ADDENDUM.read_bytes()
    text = raw.decode()
    block = text.split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0]
    return json.loads(block[block.index("{"):block.rindex("}") + 1]), hashlib.sha256(raw).hexdigest()


def records(plan: dict, sha: str) -> tuple[dict, dict, list[str]]:
    few, zero, left_out = {}, {}, []
    val = plan["scored_ids"][TEST]
    for p in sorted(RUNS.glob("draws__*.json")):
        r = json.loads(p.read_text())
        if r["addendum_sha256"] != sha:
            left_out.append(p.name)
            continue
        if r["k"] == 0:
            start = plan["starts"][TEST][r["init"]]
            assert r["init_weights"]["sha256"] == start["sha256"] and r["threshold"] == start["zero_threshold"] and r["scored_ids"] == val, p.name
            zero[r["init"]] = np.array([row["dice"] for row in r["per_image"]])
            continue
        v, k, d, init = r["variant"], r["k"], r["draw"], r["init"]
        want_steps = plan["steps"][str(k)]
        assert r["steps"] == want_steps and r["lr"] == RATE[v] and r["seed"] == 100 + d and r["scored_ids"] == val and r["n_train"] == k, p.name
        assert r["train_ids"] == plan["draw_ids"][TEST][str(k)][d], p.name
        assert (init == "scratch" and r["init_weights"] is None) or r["init_weights"]["sha256"] == plan["starts"][TEST][init]["sha256"], p.name
        assert [row["sid"] for row in r["per_image"]] == val == [row["sid"] for row in r["wider_grid"]["per_image"]], p.name
        assert abs(np.mean([row["dice"] for row in r["per_image"]]) - r["summary"]["dice"]["mean"]) < 1e-12, p.name
        few[(v, k, d, init)] = (np.array([row["dice"] for row in r["per_image"]]), np.array([row["dice"] for row in r["wider_grid"]["per_image"]]), r)
    return few, zero, left_out


def sd(x: np.ndarray) -> float:
    return float(np.std(x, ddof=1))


def t_two_sided(t: float, df: float) -> float:
    """Two-sided p of Student's t by Simpson's rule on the density, from 0 to |t|."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    n = 20000
    xs = np.linspace(0.0, abs(t), n + 1)
    ys = c * (1 + xs ** 2 / df) ** (-(df + 1) / 2)
    area = (xs[1] - xs[0]) / 3 * (ys[0] + ys[-1] + 4 * ys[1:-1:2].sum() + 2 * ys[2:-1:2].sum())
    return float(1.0 - 2.0 * area)


def the_word(dd: np.ndarray, w: float, floor: float) -> str:
    one_sign = bool((dd > 0).all() or (dd < 0).all())
    return "the draws differ" if one_sign and abs(dd.mean()) > w and abs(dd.mean()) >= floor else "no difference that can be read"


def first_rule(d: np.ndarray, dw: np.ndarray, floor: float) -> str:
    """The first test's rule of one cell, written again: one sign, mean above spread, not under the floor, the wider grid the same."""
    def one(x: np.ndarray) -> str:
        if ((x > 0).all() or (x < 0).all()) and abs(x.mean()) > sd(x) and abs(x.mean()) >= floor:
            return "up" if x.mean() > 0 else "down"
        return "nothing"
    a = one(d)
    return a if a == "nothing" or one(dw) == a else "nothing"


def one(few: dict, plan: dict, v: str, k: int) -> dict:
    floor = plan["floors"][TEST]
    sets = plan["sets"][TEST]
    have = lambda a: all((v, k, d, a) in few for d in (0, 1, 2))  # noqa: E731
    arr = lambda a, g=0: np.stack([few[(v, k, d, a)][g] for d in (0, 1, 2)])  # noqa: E731  [draw, image]
    if not all(have(a) for a in sets["U"][:2] + sets["null"][:2]):
        return {"reading": None}
    n_tr = 3 if have(sets["U"][2]) and have(sets["null"][2]) else 2
    u, n = sets["U"][:n_tr], sets["null"][:n_tr]
    out: dict = {"reading": "made", "trainings_each": n_tr}
    for g, name in ((0, "harness_grid"), (1, "wider_grid")):
        au, an = np.stack([arr(a, g) for a in u]), np.stack([arr(a, g) for a in n])  # [training, draw, image]
        dd = an.mean(axis=(0, 2)) - au.mean(axis=(0, 2))
        ws = {}
        for label, block, names in (("U", au, u), ("null", an, n)):
            for i in range(n_tr):
                for j in range(i + 1, n_tr):
                    ws[f"{names[i]} minus {names[j]}"] = float((block[i].mean(axis=1) - block[j].mean(axis=1)).mean())
        w = max(abs(x) for x in ws.values())
        loo = [float((np.delete(an, i, axis=2).mean(axis=(0, 2)) - np.delete(au, i, axis=2).mean(axis=(0, 2))).mean()) for i in range(au.shape[2])]
        out[name] = {"per_draw": dd.tolist(), "mean": float(dd.mean()), "sd": sd(dd), "W": w, "within": ws, "range_without_one_image": [min(loo), max(loo)], "without_one_image": loo,
                     "word": the_word(dd, w, floor), "singles": {f"{a} minus {b}": float((arr(a, g).mean(axis=1) - arr(b, g).mean(axis=1)).mean()) for a in n for b in u}}
    h = out["harness_grid"]
    sign = 1.0 if h["mean"] > 0 else -1.0
    passes = [abs(x) > h["W"] and abs(x) >= floor and x * sign > 0 for x in h["without_one_image"]]
    one_sign = all(x > 0 for x in h["per_draw"]) or all(x < 0 for x in h["per_draw"])
    out["marks"] = ((["OTHER WORD ON THE WIDER GRID"] if out["wider_grid"]["word"] != h["word"] else []) + (["THIN"] if h["word"] == "the draws differ" and not all(passes) else [])
                    + (["NEAR"] if h["word"] != "the draws differ" and one_sign and any(passes) else []))
    out["seed_by_seed_mean"] = float(np.mean([(arr(a).mean(axis=1) - arr(b).mean(axis=1)).mean() for a, b in zip(n, u)]))
    if n_tr == 3:
        mu, mn = np.array([arr(a).mean() for a in u]), np.array([arr(a).mean() for a in n])
        va, vb = mn.var(ddof=1) / 3, mu.var(ddof=1) / 3
        t = float((mn.mean() - mu.mean()) / math.sqrt(va + vb))
        df = float((va + vb) ** 2 / (va ** 2 / 2 + vb ** 2 / 2))
        out["welch"] = {"t": t, "df": df, "p_two_sided": t_two_sided(t, df)}
    out["rough_count"] = max(1, math.ceil(4 * h["mean"] ** 2 / floor ** 2 - 1e-12))
    if have("scratch"):
        vs = {}
        for a in plan["inits"][TEST][1:]:
            if have(a):
                d, dw = arr(a).mean(axis=1) - arr("scratch").mean(axis=1), arr(a, 1).mean(axis=1) - arr("scratch", 1).mean(axis=1)
                vs[a] = {"mean": float(d.mean()), "sd": sd(d), "reading": first_rule(d, dw, floor)}
        out["against_scratch"] = vs
        sr = {}
        for sname, members in (("U", u), ("null", n), ("earlier", [m for m in sets["earlier"] if have(m)])):
            if members:
                words = {vs[m]["reading"] for m in members}
                sr[sname] = {"reading": words.pop() if len(words) == 1 else "the trainings differ",
                             "gain": float(np.mean([arr(m).mean(axis=1) for m in members], axis=0).mean() - arr("scratch").mean())}
        out["set_against_scratch"] = sr
        out["hangs_on_the_draw"] = sr["U"]["reading"] != sr["null"]["reading"]
    e = [m for m in sets["earlier"] if have(m)]
    if len(e) == 2:
        ae = np.stack([arr(a) for a in e])
        au, an = np.stack([arr(a) for a in u]), np.stack([arr(a) for a in n])
        out["earlier"] = {"minus_U": float((ae.mean(axis=(0, 2)) - au.mean(axis=(0, 2))).mean()), "minus_null": float((ae.mean(axis=(0, 2)) - an.mean(axis=(0, 2))).mean()),
                          "within": float((ae[0].mean(axis=1) - ae[1].mean(axis=1)).mean()),
                          "minus_U_per_draw": (ae.mean(axis=(0, 2)) - au.mean(axis=(0, 2))).tolist(), "minus_null_per_draw": (ae.mean(axis=(0, 2)) - an.mean(axis=(0, 2))).tolist()}
    return out


def compare(mine: dict, theirs: dict) -> list[str]:
    """Where the second computation and dr_tables.py's results.json differ."""
    bad: list[str] = []

    def close(what: str, a, b) -> None:  # noqa: ANN001
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            if abs(a - b) > TOL:
                bad.append(f"{what}: {a!r} here, {b!r} in results.json")
        elif isinstance(a, list) and isinstance(b, list) and a and len(a) == len(b) and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in a + b):
            if max(abs(x - y) for x, y in zip(a, b)) > TOL:
                bad.append(f"{what}: {a!r} here, {b!r} in results.json")
        elif a != b:
            bad.append(f"{what}: {a!r} here, {b!r} in results.json")

    for key, m in mine["cells"].items():
        t = theirs["cells"][key]
        if m["reading"] is None:
            close(f"{key} no reading", None, t.get("reading"))
            continue
        h, r = m["harness_grid"], t["reading"]
        close(f"{key} trainings", m["trainings_each"], r["trainings_each"])
        for f in ("per_draw", "mean", "sd", "W", "range_without_one_image", "word"):
            close(f"{key} {f}", h[f], r[f])
        for f in ("per_draw", "mean", "sd", "W", "word"):
            close(f"{key} wider grid {f}", m["wider_grid"][f], r["wider_grid"][f])
        close(f"{key} marks", m["marks"], r["marks"])
        for pair, val in h["within"].items():
            close(f"{key} within {pair}", val, next(x["mean"] for x in r["within"] if x["pair"] == pair))
        for pair, val in h["singles"].items():
            close(f"{key} single {pair}", val, r["singles"][pair]["mean"])
        close(f"{key} seed by seed", m["seed_by_seed_mean"], t["seed_by_seed"]["mean"])
        close(f"{key} rough count", m["rough_count"], t["rough_count_of_draws_for_the_floor"])
        if "welch" in m:
            for f in ("t", "df"):  # a ratio with a small denominator: held to a millionth of its size, not to 1e-12
                if abs(m["welch"][f] - t["welch"][f]) > 1e-6 * max(1.0, abs(m["welch"][f])):
                    bad.append(f"{key} welch {f}: {m['welch'][f]} here, {t['welch'][f]} in results.json")
            if abs(m["welch"]["p_two_sided"] - t["welch"]["p_two_sided"]) > 1e-6:
                bad.append(f"{key} welch p: {m['welch']['p_two_sided']} here, {t['welch']['p_two_sided']} in results.json")
        else:
            close(f"{key} no welch", None, t.get("welch"))
        for a, x in m.get("against_scratch", {}).items():
            for f in ("mean", "sd", "reading"):
                close(f"{key} {a} against scratch {f}", x[f], t["against_scratch"][a][f])
        for s, x in m.get("set_against_scratch", {}).items():
            close(f"{key} set {s} reading", x["reading"], t["set_against_scratch"][s]["reading"])
            close(f"{key} set {s} gain", x["gain"], t["set_against_scratch"][s]["gain"])
        if "hangs_on_the_draw" in m:
            close(f"{key} hangs on the draw", m["hangs_on_the_draw"], t["reading_against_scratch_hangs_on_the_draw"])
        if "earlier" in m:
            close(f"{key} earlier minus U", m["earlier"]["minus_U"], t["earlier"]["minus_U"]["mean"])
            close(f"{key} earlier minus null", m["earlier"]["minus_null"], t["earlier"]["minus_null"]["mean"])
            close(f"{key} earlier within", m["earlier"]["within"], t["earlier"]["within"][0]["mean"])
        else:
            close(f"{key} no earlier", None, t.get("earlier"))
    for k, w in mine["after_k"].items():
        close(f"after {k} labels", w, theirs["after_k"][k]["word"])
    if mine["zero"] is not None:
        z = theirs["zero_label"]
        close("no label: D_0", mine["zero"]["D_0"], z["null_minus_U"]["mean"])
        close("no label: W_0", mine["zero"]["W_0"], z["W_0"])
        close("no label: range", mine["zero"]["range_without_one_image"], z["null_minus_U"]["range_without_one_image"])
        close("no label: earlier minus U", mine["zero"]["earlier_minus_U"], z["earlier_minus_U"]["mean"])
        close("no label: earlier minus null", mine["zero"]["earlier_minus_null"], z["earlier_minus_null"]["mean"])
    close("trainings with a record", mine["trainings_with_a_record"], theirs["trainings_with_a_record"])
    close("first test's cells made again", [x["same"] for x in mine["first_test"]], [x["same"] for x in theirs["first_test_cells_made_again"]])
    return bad


def main() -> int:
    plan, sha = the_plan()
    few, zero, left_out = records(plan, sha)
    cells = {f"{v}|{k}": one(few, plan, v, k) for v in ("fast", "slow") for k in KS}
    after = {}
    for k in KS:
        a, b = cells[f"fast|{k}"], cells[f"slow|{k}"]
        if a["reading"] is None or b["reading"] is None:
            after[str(k)] = "no reading"
            continue
        wa, wb = a["harness_grid"]["word"], b["harness_grid"]["word"]
        s = "s" if k > 1 else ""
        if wa == wb == "the draws differ" and (a["harness_grid"]["mean"] > 0) == (b["harness_grid"]["mean"] > 0):
            after[str(k)] = f"the draws differ after {k} label{s}"
        elif wa == wb == "no difference that can be read":
            after[str(k)] = f"no difference that can be read after {k} label{s}"
        else:
            after[str(k)] = "it depends on the rate"
    z = None
    sets = plan["sets"][TEST]
    if all(m in zero for ms in sets.values() for m in ms):
        zu, zn, ze = (np.stack([zero[m] for m in sets[s]]) for s in ("U", "null", "earlier"))
        w0 = max(abs(float(block[i].mean() - block[j].mean())) for block in (zu, zn) for i in range(3) for j in range(i + 1, 3))
        loo = [float(np.delete(zn, i, axis=1).mean() - np.delete(zu, i, axis=1).mean()) for i in range(10)]
        z = {"D_0": float(zn.mean() - zu.mean()), "W_0": w0, "range_without_one_image": [min(loo), max(loo)], "earlier_minus_U": float(ze.mean() - zu.mean()), "earlier_minus_null": float(ze.mean() - zn.mean()),
             "dice": {m: float(zero[m].mean()) for m in zero}}
    first = []
    for v, mine_name, their_name in (("fast", "scratch", "scratch"), ("slow", "earlier_s0", "g1lumen_units_inner")):
        if "--no-first-test" in sys.argv:  # the planted tests of the tables: made-up records are no cells of the first test
            break
        for k in KS:
            for d in (0, 1, 2):
                if (v, k, d, mine_name) not in few:
                    continue
                a = few[(v, k, d, mine_name)][2]
                b = json.loads((EVAL / "few_dev" / "runs" / f"fewdev__{TEST}__unet__k{k}__d{d}__{their_name}.json").read_text())
                same = all(a[f] == b[f] for f in ("threshold", "select_score", "loss_first", "loss_last", "per_image", "wider_grid", "steps", "lr", "seed", "train_ids", "scored_ids"))
                first.append({"cell": f"{mine_name} at {a['lr']}, k = {k}, draw {d}", "same": bool(same)})
    doc = {"addendum_sha256": sha, "trainings_with_a_record": len(few), "left_out": left_out, "cells": cells, "after_k": after, "zero": z, "first_test": first}
    results = ROOT / "results.json"
    bad = compare(doc, json.loads(results.read_text())) if results.exists() else ["no results.json to compare with"]
    doc["differences_to_results_json"] = bad
    doc["written_utc"] = __import__("time").strftime("%Y-%m-%d %H:%M:%S", __import__("time").gmtime())
    (ROOT / "check.json").write_text(json.dumps(doc, indent=1))
    n_cells = sum(1 for c in cells.values() if c["reading"] == "made")
    print(f"{doc['written_utc']} second computation: {len(few)} trainings, {len(zero)} readings with no label, {n_cells} of 6 cells read; "
          + ("THE SAME as results.json in every number compared" if not bad else f"{len(bad)} DIFFERENCES to results.json:"))
    for line in bad[:40]:
        print("   ", line)
    for key, c in cells.items():
        if c["reading"] == "made":
            h = c["harness_grid"]
            print(f"    {key}: D {h['mean']:+.4f} ({', '.join(f'{x:+.4f}' for x in h['per_draw'])}), W {h['W']:.4f}, without one image {h['range_without_one_image'][0]:+.4f} to {h['range_without_one_image'][1]:+.4f}: {h['word']} {c['marks']}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
