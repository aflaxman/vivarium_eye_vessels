"""The tables of the experiment on two draws of one simulated set, from the records, by the rule of the addendum (section 4). No PyTorch.

    python -I -B dr_tables.py            writes ../results.md and ../results.json from ../runs/

Nothing is chosen here: every word comes from the functions below, which are the addendum's rule written down.
The reading of a start against scratch is the first test's own: read_cell() of an unchanged copy of its fd_tables.py.
A second computation with separate code is dr_check.py.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
from fd_tables import read_cell  # noqa: E402  the first test's rule of one cell, unchanged

TEST = "octa500_3m"
RATES = (("fast", 0.002), ("slow", 0.0003))
KS = (1, 5, 20)
DIFFER, NOTHING = "the draws differ", "no difference that can be read"
FIRST_SAME = ("threshold", "select_score", "loss_first", "loss_last", "per_image", "wider_grid", "steps", "lr", "seed", "train_ids", "scored_ids")


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def sd(xs: list[float]) -> float:
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) if len(xs) > 1 else 0.0


def betacf(a: float, b: float, x: float) -> float:
    """Continued fraction of the incomplete beta function (Lentz)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 400):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * betacf(a, b, x) / a
    return 1.0 - front * betacf(b, a, 1.0 - x) / b


def welch(a: list[float], b: list[float]) -> dict | None:
    """Welch's test of two small groups of per-training means: t, degrees of freedom, two-sided p."""
    if len(a) < 3 or len(b) < 3:
        return None
    va, vb = sd(a) ** 2 / len(a), sd(b) ** 2 / len(b)
    if va + vb == 0.0:
        return None
    t = (mean(a) - mean(b)) / math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    return {"t": t, "df": df, "p_two_sided": betainc(df / 2.0, 0.5, df / (df + t * t))}


def load_records(plan: dict, sha: str) -> tuple[dict, dict, list[str]]:
    """(trainings, readings with no label, problems). A record under another addendum, or one that is not its cell of the plan, is named and not used."""
    runs, zero, problems = {}, {}, []
    starts = plan["starts"][TEST]
    cells = fd_plan.cells(plan)
    for p in sorted(fd_paths.RUNS.glob(fd_plan.PREFIX + "*.json")):
        rec = json.loads(p.read_text())
        if rec.get("addendum_sha256") != sha:
            problems.append(f"{p.name}: made under another addendum; not used")
            continue
        if rec.get("stage") == "zero_shot_draws":
            init = rec["init"]
            ok = (init in starts and rec["init_weights"]["sha256"] == starts[init]["sha256"] and rec["threshold"] == starts[init]["zero_threshold"]
                  and rec["scored_ids"] == plan["scored_ids"][TEST] and rec["largest_difference_to_that_record"] <= 1e-9 and rec["name"] == fd_plan.zero_name(TEST, init))
            if not ok:
                problems.append(f"{p.name}: not the reading the plan names; not used")
                continue
            zero[init] = rec
            continue
        key = (rec.get("variant"), rec.get("test_set"), rec.get("k"), rec.get("draw"), rec.get("init"))
        if rec.get("stage") != "few_labels_draws" or key not in cells:
            problems.append(f"{p.name}: no cell of the plan; not used")
            continue
        variant, _, k, draw, init = key
        steps, lr = fd_plan.numbers(plan, variant, k, init)
        ok = (rec["steps"] == steps and rec["lr"] == lr and rec["seed"] == plan["seed_base"] + draw and rec["scored_ids"] == plan["scored_ids"][TEST]
              and rec["train_ids"] == plan["draw_ids"][TEST][str(k)][plan["draws"].index(draw)] and rec["n_train"] == k and rec["name"] == p.stem
              and (rec["init_weights"] is None) == (init == fd_plan.SCRATCH) and (init == fd_plan.SCRATCH or rec["init_weights"]["sha256"] == starts[init]["sha256"])
              and rec["fine_tuned_weights_kept"] is False and [r["sid"] for r in rec["per_image"]] == plan["scored_ids"][TEST]
              and [r["sid"] for r in rec["wider_grid"]["per_image"]] == plan["scored_ids"][TEST] and rec["crop"] == plan["window_px"] and rec["batch"] == plan["batch"])
        if not ok:
            problems.append(f"{p.name}: its numbers are not those of its cell in the plan; not used")
            continue
        runs[(variant, k, draw, init)] = rec
    return runs, zero, problems


def images(rec: dict, wide: bool = False) -> list[float]:
    rows = rec["wider_grid"]["per_image"] if wide else rec["per_image"]
    return [r["dice"] for r in rows]


class Cell:
    """The scores of one k and rate: S(start, draw) as the list of the ten per-image Dice values, on one grid."""

    def __init__(self, runs: dict, variant: str, k: int, draws: list[int], wide: bool = False) -> None:
        self.variant, self.k, self.draws, self.wide = variant, k, draws, wide
        self.img = {(init, d): images(rec, wide) for (v, kk, d, init), rec in runs.items() if v == variant and kk == k}

    def complete(self, init: str) -> bool:
        return all((init, d) in self.img for d in self.draws)

    def score(self, init: str, d: int, without: int | None = None) -> float:
        xs = self.img[(init, d)]
        return mean(xs if without is None else [x for i, x in enumerate(xs) if i != without])

    def set_mean(self, members: list[str], d: int, without: int | None = None) -> float:
        return mean([self.score(m, d, without) for m in members])


def counting(cell: Cell, plan: dict) -> tuple[list[str], list[str]]:
    """The trainings of U and of null that count at this k and rate (addendum 4.4): s0 and s1, and s2 where both sets have it; ([], []) where s0 and s1 are not all there."""
    u, n = plan["sets"][TEST]["U"], plan["sets"][TEST]["null"]
    if not all(cell.complete(m) for m in u[:2] + n[:2]):
        return [], []
    if cell.complete(u[2]) and cell.complete(n[2]):
        return list(u), list(n)
    return u[:2], n[:2]


def within(cell: Cell, members: list[str]) -> list[dict]:
    out = []
    for a, b in itertools.combinations(members, 2):
        ws = [cell.score(a, d) - cell.score(b, d) for d in cell.draws]
        out.append({"pair": f"{a} minus {b}", "per_draw": ws, "mean": mean(ws), "sd": sd(ws)})
    return out


def word_of(dd: list[float], big_w: float, floor: float) -> tuple[str, str]:
    """The rule of the addendum, 4.2 (iii): (word, why)."""
    m = mean(dd)
    one_sign = all(x > 0 for x in dd) or all(x < 0 for x in dd)
    if not one_sign:
        return NOTHING, "the three draws of the labelled images do not agree in sign"
    if not abs(m) > big_w:
        return NOTHING, "the difference is not larger than the largest difference between two trainings of one draw"
    if abs(m) < floor:
        return NOTHING, f"the difference is under the floor of {floor:.3f}"
    return DIFFER, ("null above U" if m > 0 else "null below U")


def between(cell: Cell, a_members: list[str], b_members: list[str], floor: float, big_w: float | None) -> dict:
    """a minus b: per draw of the labelled images, mean, spread, every single value, the range without one validation image."""
    dd = [cell.set_mean(a_members, d) - cell.set_mean(b_members, d) for d in cell.draws]
    n_img = len(next(iter(cell.img.values())))
    loo = [mean([cell.set_mean(a_members, d, i) - cell.set_mean(b_members, d, i) for d in cell.draws]) for i in range(n_img)]
    singles = {f"{a} minus {b}": [cell.score(a, d) - cell.score(b, d) for d in cell.draws] for a in a_members for b in b_members}
    out = {"per_draw": dd, "mean": mean(dd), "sd": sd(dd), "without_one_image": loo, "range_without_one_image": [min(loo), max(loo)],
           "singles": {key: {"per_draw": v, "mean": mean(v)} for key, v in singles.items()}, "a": a_members, "b": b_members}
    if big_w is not None:
        out["word"], out["why"] = word_of(dd, big_w, floor)
    return out


def marks(d: dict, big_w: float, floor: float, wide_word: str) -> list[str]:
    out = []
    if wide_word != d["word"]:
        out.append("OTHER WORD ON THE WIDER GRID")
    sign = 1.0 if d["mean"] > 0 else -1.0
    passes = [abs(x) > big_w and abs(x) >= floor and x * sign > 0 for x in d["without_one_image"]]
    one_sign = all(x > 0 for x in d["per_draw"]) or all(x < 0 for x in d["per_draw"])
    if d["word"] == DIFFER and not all(passes):
        out.append("THIN")
    if d["word"] == NOTHING and one_sign and any(passes):
        out.append("NEAR")
    return out


def against_scratch(cell: Cell, wide: Cell, init: str, floor: float) -> dict:
    ds = [cell.score(init, d) - cell.score(fd_plan.SCRATCH, d) for d in cell.draws]
    dw = [wide.score(init, d) - wide.score(fd_plan.SCRATCH, d) for d in cell.draws]
    reading, why = read_cell(ds, dw, floor, len(cell.draws))
    n_img = len(cell.img[(init, cell.draws[0])])
    loo = [mean([cell.score(init, d, i) - cell.score(fd_plan.SCRATCH, d, i) for d in cell.draws]) for i in range(n_img)]
    return {"per_draw": ds, "mean": mean(ds), "sd": sd(ds), "per_draw_wider_grid": dw, "mean_wider_grid": mean(dw), "reading": reading, "why": why,
            "range_without_one_image": [min(loo), max(loo)]}


def set_reading(readings: list[str]) -> str:
    return readings[0] if len(set(readings)) == 1 else "the trainings differ"


def one_cell(runs: dict, plan: dict, variant: str, k: int) -> dict:
    floor = plan["floors"][TEST]
    draws = plan["draws"]
    cell, wide = Cell(runs, variant, k, draws), Cell(runs, variant, k, draws, wide=True)
    sets = plan["sets"][TEST]
    out: dict = {"variant": variant, "k": k, "records": sum(1 for key in runs if key[0] == variant and key[1] == k)}
    u, n = counting(cell, plan)
    out["trainings_that_count"] = {"U": u, "null": n}
    arms = [a for a in plan["inits"][TEST] if cell.complete(a)]
    out["scores"] = {a: {"per_draw": [cell.score(a, d) for d in draws], "mean": mean([cell.score(a, d) for d in draws]),
                         "per_draw_wider_grid": [wide.score(a, d) for d in draws],
                         "thresholds": [runs[(variant, k, d, a)]["threshold"] for d in draws], "thresholds_wider_grid": [runs[(variant, k, d, a)]["wider_grid"]["threshold"] for d in draws],
                         "ceiling": [bool(runs[(variant, k, d, a)]["output_check"]["ceiling"]) for d in draws],
                         "pictures_with_nothing_marked": [runs[(variant, k, d, a)]["output_check"]["pictures_with_nothing_marked"] for d in draws],
                         "loss_last": [runs[(variant, k, d, a)]["loss_last"] for d in draws]} for a in arms}
    if not u:
        out["reading"] = None
        return out

    def pair(um: list[str], nm: list[str]) -> dict:
        w_rows = [dict(r, set="U") for r in within(cell, um)] + [dict(r, set="null") for r in within(cell, nm)]
        big_w = max(abs(r["mean"]) for r in w_rows)
        d = between(cell, nm, um, floor, big_w)
        w_wide = max(abs(r["mean"]) for r in within(wide, um) + within(wide, nm))
        dw = between(wide, nm, um, floor, w_wide)
        d.update(W=big_w, W_pair=max(w_rows, key=lambda r: abs(r["mean"]))["pair"], within=w_rows, floor=floor,
                 wider_grid={"per_draw": dw["per_draw"], "mean": dw["mean"], "sd": dw["sd"], "W": w_wide, "word": dw["word"], "why": dw["why"]})
        d["marks"] = marks(d, big_w, floor, dw["word"])
        return d

    out["reading"] = pair(u, n)
    out["reading"]["trainings_each"] = len(u)
    if len(u) == 3:
        out["with_s0_and_s1_alone"] = pair(u[:2], n[:2])
    # descriptions (addendum 4.7)
    seedwise = {}
    for a, b in zip(n, u):
        ds = [cell.score(a, d) - cell.score(b, d) for d in draws]
        seedwise[f"{a} minus {b}"] = {"per_draw": ds, "mean": mean(ds)}
    out["seed_by_seed"] = {"pairs": seedwise, "mean": mean([v["mean"] for v in seedwise.values()])}
    per_training = {m: mean([cell.score(m, d) for d in draws]) for m in u + n}
    out["per_training_means"] = per_training
    out["welch"] = welch([per_training[m] for m in n], [per_training[m] for m in u])
    big_d = out["reading"]["mean"]
    out["rough_count_of_draws_for_the_floor"] = max(1, math.ceil(4.0 * big_d * big_d / (floor * floor) - 1e-12))
    # each start against scratch at this rate (addendum 4.6)
    if cell.complete(fd_plan.SCRATCH):
        vs = {a: against_scratch(cell, wide, a, floor) for a in arms if a != fd_plan.SCRATCH}
        out["against_scratch"] = vs
        out["set_against_scratch"] = {}
        for sname, members in (("U", u), ("null", n), ("earlier", [m for m in sets["earlier"] if cell.complete(m)])):
            if members and all(m in vs for m in members):
                gains = [cell.set_mean(members, d) - cell.score(fd_plan.SCRATCH, d) for d in draws]
                out["set_against_scratch"][sname] = {"reading": set_reading([vs[m]["reading"] for m in members]), "readings": {m: vs[m]["reading"] for m in members},
                                                     "gain_per_draw": gains, "gain": mean(gains), "trainings": members}
        if "U" in out["set_against_scratch"] and "null" in out["set_against_scratch"]:
            ru, rn = out["set_against_scratch"]["U"]["reading"], out["set_against_scratch"]["null"]["reading"]
            out["reading_against_scratch_hangs_on_the_draw"] = ru != rn
    # the earlier set (addendum 4.5): a description
    e = [m for m in sets["earlier"] if cell.complete(m)]
    if len(e) == len(sets["earlier"]):
        out["earlier"] = {"minus_U": between(cell, e, u, floor, None), "minus_null": between(cell, e, n, floor, None), "within": within(cell, e),
                          "minus_U_wider_grid_mean": between(wide, e, u, floor, None)["mean"], "minus_null_wider_grid_mean": between(wide, e, n, floor, None)["mean"]}
    return out


def after_k(cells: dict, k: int) -> dict:
    """Over the two rates (addendum 4.2): the word after k labels."""
    r = {v: (cells[(v, k)]["reading"] or {}) for v, _ in RATES}
    if not all(r[v] for v in r):
        return {"word": "no reading", "why": "a rate has fewer than three draws of the labelled images for s0 and s1 of U and of null"}
    words = {v: r[v]["word"] for v in r}
    signs = {v: (r[v]["mean"] > 0) for v in r}
    if all(w == DIFFER for w in words.values()) and len(set(signs.values())) == 1:
        return {"word": f"the draws differ after {k} label{'s' if k > 1 else ''}", "by_rate": words}
    if all(w == NOTHING for w in words.values()):
        return {"word": f"no difference that can be read after {k} label{'s' if k > 1 else ''}", "by_rate": words}
    return {"word": "it depends on the rate", "by_rate": words}


def zero_label(zero: dict, plan: dict) -> dict | None:
    sets = plan["sets"][TEST]
    if not all(m in zero for ms in sets.values() for m in ms):
        return None
    img = {m: images(zero[m]) for ms in sets.values() for m in ms}
    sc = lambda m, without=None: mean(img[m] if without is None else [x for i, x in enumerate(img[m]) if i != without])  # noqa: E731
    sm = lambda ms, without=None: mean([sc(m, without) for m in ms])  # noqa: E731
    u, n, e = sets["U"], sets["null"], sets["earlier"]
    out = {"dice": {m: sc(m) for m in img}, "thresholds": {m: zero[m]["threshold"] for m in img}, "set_means": {s: sm(ms) for s, ms in sets.items()}}

    def diff(a: list[str], b: list[str]) -> dict:
        loo = [sm(a, i) - sm(b, i) for i in range(10)]
        return {"mean": sm(a) - sm(b), "singles": {f"{x} minus {y}": sc(x) - sc(y) for x in a for y in b}, "range_without_one_image": [min(loo), max(loo)]}

    w = {f"{a} minus {b}": sc(a) - sc(b) for ms in (u, n) for a, b in itertools.combinations(ms, 2)}
    out["null_minus_U"] = diff(n, u)
    out["W_0"] = max(abs(x) for x in w.values())
    out["within"] = w
    out["null_minus_U"]["larger_than_W_0"] = abs(out["null_minus_U"]["mean"]) > out["W_0"]
    out["null_minus_U"]["not_under_the_floor"] = abs(out["null_minus_U"]["mean"]) >= plan["floors"][TEST]
    out["earlier_minus_U"], out["earlier_minus_null"] = diff(e, u), diff(e, n)
    out["earlier_within"] = sc(e[0]) - sc(e[1])
    known = plan["known_before"]["zero_label"]
    out["reading_2_from_the_tree_experiments_records"] = {m: {"threshold": known[m]["reading_2_threshold"], "dice": known[m]["reading_2_dice"]} for m in img}
    out["reading_2_set_means"] = {s: mean([known[m]["reading_2_dice"] for m in ms]) for s, ms in sets.items()}
    out["same_as_the_records"] = {m: zero[m]["largest_difference_to_that_record"] for m in img}
    out["weights_form"] = {m: zero[m]["weights_memory_format"] for m in img}
    return out


def made_again(runs: dict) -> list[dict]:
    """The cells of the first test that this experiment made again: the nine runs from scratch at 0.002 and the nine of earlier_s0 at 0.0003."""
    out = []
    for (variant, mine, theirs) in (("fast", "scratch", "scratch"), ("slow", "earlier_s0", "g1lumen_units_inner")):
        for k in KS:
            for d in (0, 1, 2):
                rec = runs.get((variant, k, d, mine))
                if rec is None:
                    continue
                first = json.loads((fd_paths.FIRST_RUNS / f"fewdev__{TEST}__unet__k{k}__d{d}__{theirs}.json").read_text())
                differ = [f for f in FIRST_SAME if rec.get(f) != first.get(f)]
                gap = abs(mean(images(rec)) - mean(images(first)))
                out.append({"cell": f"{mine} at {rec['lr']}, k = {k}, draw {d}", "first_test_record": f"fewdev__{TEST}__unet__k{k}__d{d}__{theirs}", "same": not differ, "fields_that_differ": differ,
                            "dice_mine": mean(images(rec)), "dice_first_test": mean(images(first)), "difference": gap})
    return out


def build() -> dict:
    plan, sha = fd_plan.load()
    runs, zero, problems = load_records(plan, sha)
    cells = {(v, k): one_cell(runs, plan, v, k) for v, _ in RATES for k in KS}
    planned = fd_plan.jobs(plan)
    doc = {"written_utc": fd_machine.utc(), "addendum_sha256": sha, "trainings_planned": sum(j["kind"] == "few" for j in planned), "trainings_with_a_record": len(runs),
           "readings_with_no_label": len(zero), "problems": problems, "floor": plan["floors"][TEST],
           "blocks": {b["name"]: {"planned": sum(1 for j in planned if j["kind"] == "few" and fd_plan.block_of_cell(plan, j["variant"], TEST, j["k"], j["init"]) == b["name"]),
                                  "with_a_record": sum(1 for (v, k, d, i) in runs if fd_plan.block_of_cell(plan, v, TEST, k, i) == b["name"])} for b in plan["blocks"] if b.get("kind") != "zero"},
           "zero_label": zero_label(zero, plan), "cells": {f"{v}|{k}": c for (v, k), c in cells.items()}, "after_k": {str(k): after_k(cells, k) for k in KS},
           "first_test_cells_made_again": made_again(runs),
           "code_versions_among_the_records": sorted({json.dumps(r["code_sha256"], sort_keys=True) for r in list(runs.values()) + list(zero.values())}).__len__(),
           "wall_seconds_of_the_trainings": {str(k): [r["wall_s"] for (v, kk, d, i), r in sorted(runs.items()) if kk == k] for k in KS},
           "ceilings": [r["name"] for r in runs.values() if r["output_check"]["ceiling"]], "nothing_marked": [r["name"] for r in runs.values() if r["output_check"]["pictures_with_nothing_marked"]],
           "thresholds_at_the_end_of_the_harness_grid": [r["name"] for r in runs.values() if r["threshold_at_end_of_grid"]]}
    z = doc["zero_label"]
    for (v, k), c in cells.items():
        if c.get("reading") and z:
            c["share_of_the_difference_with_no_label"] = c["reading"]["mean"] / z["null_minus_U"]["mean"]
    doc["summary_rows"] = summary_rows(doc, plan)
    return doc


def f(x: float | None, signed: bool = True) -> str:
    return "-" if x is None else (f"{x:+.4f}" if signed else f"{x:.4f}")


def fl(xs: list[float], signed: bool = True) -> str:
    return ", ".join(f(x, signed) for x in xs)


def rng(pair: list[float]) -> str:
    return f"{pair[0]:+.4f} to {pair[1]:+.4f}"


def summary_rows(doc: dict, plan: dict) -> list[dict]:
    rows = []
    z = doc["zero_label"]
    if z:
        d = z["null_minus_U"]
        rows.append({"k": "0 (no label)", "rate": "-", "null_minus_u": f"{f(d['mean'])} (nine single differences {min(d['singles'].values()):+.4f} to {max(d['singles'].values()):+.4f}; without one validation image {rng(d['range_without_one_image'])})",
                     "trainings_of_one_draw": f"largest difference {z['W_0']:.4f}; " + "; ".join(f"{key} {v:+.4f}" for key, v in z["within"].items()),
                     "earlier_set": f"earlier minus U {f(z['earlier_minus_U']['mean'])}, minus null {f(z['earlier_minus_null']['mean'])}; its two trainings {f(z['earlier_within'])} apart",
                     "start_minus_scratch": "no training from scratch with no label",
                     "reads": f"no word (no draws of labelled images); larger than W_0: {'yes' if d['larger_than_W_0'] else 'no'}; at or above the floor of 0.010: {'yes' if d['not_under_the_floor'] else 'no'}"})
    for k in KS:
        for v, lr in RATES:
            c = doc["cells"][f"{v}|{k}"]
            r = c.get("reading")
            if not r:
                rows.append({"k": str(k), "rate": str(lr), "null_minus_u": "not run or incomplete", "trainings_of_one_draw": "-", "earlier_set": "-", "start_minus_scratch": "-", "reads": "no reading"})
                continue
            e = c.get("earlier")
            vs = c.get("set_against_scratch", {})
            rows.append({
                "k": str(k), "rate": str(lr),
                "null_minus_u": f"{f(r['mean'])} (per draw of the labelled images {fl(r['per_draw'])}; SD {r['sd']:.4f}; without one validation image {rng(r['range_without_one_image'])}; {r['trainings_each']} trainings of each set)",
                "trainings_of_one_draw": f"W = {r['W']:.4f} ({r['W_pair']}); U: " + ", ".join(f(x["mean"]) for x in r["within"] if x["set"] == "U") + "; null: " + ", ".join(f(x["mean"]) for x in r["within"] if x["set"] == "null"),
                "earlier_set": "not run" if not e else f"earlier minus U {f(e['minus_U']['mean'])} ({fl(e['minus_U']['per_draw'])}), minus null {f(e['minus_null']['mean'])} ({fl(e['minus_null']['per_draw'])}); its two trainings {f(e['within'][0]['mean'])} apart",
                "start_minus_scratch": "; ".join(f"{s} {f(x['gain'])} ({x['reading']})" for s, x in vs.items()) + ("" if "reading_against_scratch_hangs_on_the_draw" not in c else
                                                                                                                 "; the word hangs on the draw" if c["reading_against_scratch_hangs_on_the_draw"] else "; the same word for U and null"),
                "reads": r["word"] + (f" ({r['why']})" if r["why"] else "") + ("; marks: " + ", ".join(r["marks"]) if r["marks"] else "") + f"; after {k} label{'s' if k > 1 else ''}, both rates: {doc['after_k'][str(k)]['word']}"})
    return rows


def markdown(doc: dict, plan: dict) -> str:
    L: list[str] = []
    add = L.append
    add("# Two draws of one simulated set as starts: the tables")
    add("")
    add(f"Written {doc['written_utc']} UTC by `code/dr_tables.py` from the records in `runs/`; addendum SHA-256 `{doc['addendum_sha256']}`. "
        f"{doc['trainings_with_a_record']} of {doc['trainings_planned']} trainings have a record; {doc['readings_with_no_label']} of 8 readings with no label. "
        "OCTA-500 3 mm, large vessels, Dice on the ten validation eyes 10441 to 10450 (a provisional copy; about a fifth of its eyes are diseased). No test part was opened. "
        "Every word below is the rule of the addendum, section 4; nothing was chosen afterwards. A point is 0.01 of Dice; the floor is the first test's, 0.010.")
    add("")
    add("Blocks: " + "; ".join(f"{name.split(':')[0]} {b['with_a_record']} of {b['planned']}" for name, b in doc["blocks"].items()) + ".")
    if doc["problems"]:
        add("")
        add("**Records that were not used:** " + "; ".join(doc["problems"]))
    add("")
    add("## 1. The reading: null minus U, beside what two trainings of one draw lie apart")
    add("")
    add("| k | rate | D = null minus U (mean over trainings and over the three draws of the labelled images) | per draw of the labelled images | SD | D without one validation image | W: the largest difference between two trainings of one draw | floor | the word | marks | D on the wider grid (word) |")
    add("|---|---|---|---|---|---|---|---|---|---|---|")
    z = doc["zero_label"]
    if z:
        d = z["null_minus_U"]
        add(f"| 0 (no label) | - | {f(d['mean'])} | - | - | {rng(d['range_without_one_image'])} | {z['W_0']:.4f} | 0.010 | no word: no draws of labelled images (larger than W_0: {'yes' if d['larger_than_W_0'] else 'no'}; "
            f"at or above the floor: {'yes' if d['not_under_the_floor'] else 'no'}) | | reading 2 of the tree experiment: {f(z['reading_2_set_means']['null'] - z['reading_2_set_means']['U'])} |")
    for k in KS:
        for v, lr in RATES:
            c = doc["cells"][f"{v}|{k}"]
            r = c.get("reading")
            if not r:
                add(f"| {k} | {lr} | not run or incomplete ({c['records']} records) | | | | | | no reading | | |")
                continue
            add(f"| {k} | {lr} | **{f(r['mean'])}** ({r['trainings_each']} trainings each) | {fl(r['per_draw'])} | {r['sd']:.4f} | {rng(r['range_without_one_image'])} | {r['W']:.4f} ({r['W_pair']}) | {r['floor']:.3f} | "
                f"**{r['word']}**{': ' + r['why'] if r['why'] else ''} | {', '.join(r['marks'])} | {f(r['wider_grid']['mean'])} ({r['wider_grid']['word']}) |")
    add("")
    add("| k | after k labels, both rates |")
    add("|---|---|")
    for k in KS:
        add(f"| {k} | **{doc['after_k'][str(k)]['word']}** |")
    add("")
    add("W of all ten validation images is used for the marks. Where three trainings of each set count, the same numbers with s0 and s1 alone (a description):")
    add("")
    add("| k | rate | D with s0 and s1 alone | per draw | W | word |")
    add("|---|---|---|---|---|---|")
    for k in KS:
        for v, lr in RATES:
            t = doc["cells"][f"{v}|{k}"].get("with_s0_and_s1_alone")
            if t:
                add(f"| {k} | {lr} | {f(t['mean'])} | {fl(t['per_draw'])} | {t['W']:.4f} | {t['word']} |")
    add("")
    add("## 2. With no label (block z; a description, no word)")
    add("")
    if z:
        add("| start | threshold of its record | Dice (this experiment's reading; it is its record's number) | largest difference to its record | reading 2 of the tree experiment (threshold from the 140 real training images; from its records) |")
        add("|---|---|---|---|---|")
        for m in z["dice"]:
            add(f"| `{m}` | {z['thresholds'][m]} | {z['dice'][m]:.4f} | {z['same_as_the_records'][m]:.1e} | {z['reading_2_from_the_tree_experiments_records'][m]['dice']:.4f} at {z['reading_2_from_the_tree_experiments_records'][m]['threshold']} |")
        add("")
        d = z["null_minus_U"]
        add(f"Means: U {z['set_means']['U']:.4f}, null {z['set_means']['null']:.4f}, earlier {z['set_means']['earlier']:.4f}. D_0 = null minus U = {f(d['mean'])}; every single difference: "
            + "; ".join(f"{key} {v:+.4f}" for key, v in d["singles"].items()) + f". Without one validation image: {rng(d['range_without_one_image'])}. "
            f"W_0 = {z['W_0']:.4f} (" + "; ".join(f"{key} {v:+.4f}" for key, v in z["within"].items()) + "). "
            f"Earlier minus U {f(z['earlier_minus_U']['mean'])} (without one image {rng(z['earlier_minus_U']['range_without_one_image'])}), earlier minus null {f(z['earlier_minus_null']['mean'])} "
            f"({rng(z['earlier_minus_null']['range_without_one_image'])}); the two trainings of the earlier set lie {f(z['earlier_within'])} apart. "
            f"Reading 2: U {z['reading_2_set_means']['U']:.4f}, null {z['reading_2_set_means']['null']:.4f}, earlier {z['reading_2_set_means']['earlier']:.4f}.")
    else:
        add("Block z has no complete records.")
    for k in KS:
        add("")
        add(f"## {2 + KS.index(k) + 1}. k = {k}")
        for v, lr in RATES:
            c = doc["cells"][f"{v}|{k}"]
            add("")
            add(f"### k = {k}, every arm at {lr}")
            add("")
            if not c["scores"]:
                add("No complete arm.")
                continue
            add("| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |")
            add("|---|---|---|---|---|---|---|---|---|---|")
            vs = c.get("against_scratch", {})
            for a, s in c["scores"].items():
                x = vs.get(a)
                flag = (" CEILING" if any(s["ceiling"]) else "") + (" NOTHING MARKED ON A PICTURE" if any(s["pictures_with_nothing_marked"]) else "")
                add(f"| `{a}`{flag} | " + " | ".join(f"{y:.4f}" for y in s["per_draw"]) + f" | {s['mean']:.4f} | {', '.join(str(t) for t in s['thresholds'])} | {fl(s['per_draw_wider_grid'], False)} | "
                    + ("- | - | - |" if x is None else f"{f(x['mean'])} ({x['sd']:.4f}; {fl(x['per_draw'])}) | {rng(x['range_without_one_image'])} | {x['reading']}{' (' + x['why'] + ')' if x['why'] else ''} |"))
            r = c.get("reading")
            if not r:
                add("")
                add("No reading: s0 and s1 of U and of null do not all have their three draws.")
                continue
            add("")
            add(f"**Null minus U: {f(r['mean'])}** (per draw of the labelled images {fl(r['per_draw'])}; SD {r['sd']:.4f}; without one validation image {rng(r['range_without_one_image'])}; "
                f"{r['trainings_each']} trainings of each set). W = {r['W']:.4f}. **{r['word']}**{' (' + r['why'] + ')' if r['why'] else ''}{'; marks: ' + ', '.join(r['marks']) if r['marks'] else ''}.")
            add("")
            add("Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):")
            add("")
            add("| | " + " | ".join(f"minus `{b}`" for b in r["b"]) + " |")
            add("|---|" + "---|" * len(r["b"]))
            for a in r["a"]:
                add(f"| `{a}` | " + " | ".join(f"{f(r['singles'][f'{a} minus {b}']['mean'])} ({fl(r['singles'][f'{a} minus {b}']['per_draw'])})" for b in r["b"]) + " |")
            add("")
            add("What the trainings of one draw lie apart: " + "; ".join(f"{x['pair']} {f(x['mean'])} ({fl(x['per_draw'])})" for x in r["within"]) + ".")
            sa = c.get("set_against_scratch")
            if sa:
                add("")
                add("Each set against scratch at this rate: " + "; ".join(f"**{s}** gain {f(x['gain'])} ({fl(x['gain_per_draw'])}), reading: {x['reading']} ({', '.join(m + ' ' + w for m, w in x['readings'].items())})" for s, x in sa.items())
                    + ("" if "reading_against_scratch_hangs_on_the_draw" not in c else ". **The reading against scratch hangs on the draw here** (two different words for U and null)." if c["reading_against_scratch_hangs_on_the_draw"]
                       else ". The reading against scratch is the same word for U and for null."))
            e = c.get("earlier")
            if e:
                add("")
                add(f"The earlier set (other eyes; a description): earlier minus U {f(e['minus_U']['mean'])} ({fl(e['minus_U']['per_draw'])}; without one validation image {rng(e['minus_U']['range_without_one_image'])}); "
                    f"earlier minus null {f(e['minus_null']['mean'])} ({fl(e['minus_null']['per_draw'])}; {rng(e['minus_null']['range_without_one_image'])}); its two trainings: {f(e['within'][0]['mean'])} ({fl(e['within'][0]['per_draw'])}).")
            add("")
            w = c.get("welch")
            sb = c["seed_by_seed"]
            add("Descriptions (addendum 4.7; none makes a word): seed by seed " + "; ".join(f"{key} {f(x['mean'])} ({fl(x['per_draw'])})" for key, x in sb["pairs"].items()) + f"; their mean {f(sb['mean'])}. "
                + (f"Share of the difference with no label that is left: {c['share_of_the_difference_with_no_label']:+.2f}. " if "share_of_the_difference_with_no_label" in c else "")
                + ("Welch test of the per-training means: " + (f"t = {w['t']:+.2f}, {w['df']:.1f} degrees of freedom, two-sided p = {w['p_two_sided']:.3f}. " if w else "not given (fewer than three trainings of each set). "))
                + f"Rough count of draws per set for a difference of 0.010: {c['rough_count_of_draws_for_the_floor']}.")
            if v == "slow":
                first = plan["known_before"]["first_test_octa500_3m"][str(k)]["pairs"]
                add("")
                add("The yardstick (known before; the first test, every start at 0.0003): " + "; ".join(f"{name} {x['mean']:+.4f}" for name, x in first.items() if "scratch" not in name) + ".")
    add("")
    add("## 6. The cells of the first test made again")
    add("")
    ma = doc["first_test_cells_made_again"]
    if ma:
        same = sum(x["same"] for x in ma)
        add(f"{same} of {len(ma)} cells that are also cells of the first test (training from scratch at 0.002; `earlier_s0`, the first test's `g1lumen_units_inner`, at 0.0003) are the first test's record again in "
            f"threshold, score on the trained images, first and last loss, the scores of every validation image on both grids, steps, rate, seed and images.")
        for x in ma:
            if not x["same"]:
                add(f"- NOT THE SAME: {x['cell']}: {x['fields_that_differ']}; Dice {x['dice_mine']:.6f} here, {x['dice_first_test']:.6f} in the first test (difference {x['difference']:.2e}).")
    else:
        add("None has a record yet.")
    add("")
    add("## 7. What the records say of themselves")
    add("")
    add(f"Versions of the code among the records: {doc['code_versions_among_the_records']}. Networks with a ceiling: {doc['ceilings'] or 'none'}. Runs that mark nothing on a validation picture: {doc['nothing_marked'] or 'none'}. "
        f"Thresholds at an end of the harness's grid: {len(doc['thresholds_at_the_end_of_the_harness_grid'])}. Wall seconds of a training, median: "
        + ", ".join(f"k = {k}: {sorted(ws)[len(ws) // 2]:.0f} s ({len(ws)} runs)" for k, ws in doc["wall_seconds_of_the_trainings"].items() if ws) + ".")
    return "\n".join(L)


def write() -> dict:
    plan, _ = fd_plan.load()
    doc = build()
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    fd_paths.RESULTS_MD.write_text(markdown(doc, plan) + "\n")
    return doc


if __name__ == "__main__":
    d = write()
    print(f"{fd_machine.utc()} wrote {fd_paths.RESULTS_MD} and {fd_paths.RESULTS_JSON}: {d['trainings_with_a_record']} of {d['trainings_planned']} trainings have a record; "
          + "; ".join(f"k = {k}: {v['word']}" for k, v in d["after_k"].items()))
