"""The checker's own tables of the experiment on draws, from the builder's records and the TEXT of the addendum
(sections 4.1 to 4.7). No PyTorch. Nothing of the builder's code is imported; the plan block is parsed here.

    python -I -B v_tables.py [RUNS_FOLDER]  ->  verify/work/v_tables.json and a print

Part 1: every record against the rules (addendum hash, code hashes, images, numbers of the plan, times).
Part 2: the numbers and words of section 4 of the addendum.
Part 3: looks of the checker's own (marked as such): each training left out, each draw of the labelled images,
        intervals, the smallest difference that the experiment could have told from none.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import statistics as st
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
DRAWS = VERIFY.parent
EVAL = DRAWS.parent
BUILD = DRAWS / "build"
RUNS = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BUILD / "runs"
ADDENDUM = BUILD / "addendum.md"
TEST = "octa500_3m"
RATE = {"fast": 0.002, "slow": 0.0003}
KS = (1, 5, 20)
DRAW_NUMBERS = (0, 1, 2)
FLOOR = 0.010


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def plan_block() -> dict:
    text = ADDENDUM.read_text()
    block = text.split("<!-- PLAN-JSON-BEGIN -->", 1)[1].split("<!-- PLAN-JSON-END -->", 1)[0].strip()
    block = block.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(block)


def mean(x):  # noqa: ANN001, ANN201
    return float(sum(x) / len(x))


def sd(x):  # noqa: ANN001, ANN201
    return float(st.stdev(x)) if len(x) > 1 else 0.0


def one_sign(x) -> bool:  # noqa: ANN001
    return all(v > 0 for v in x) or all(v < 0 for v in x)


def main() -> int:
    plan = plan_block()
    add_sha = sha256(ADDENDUM)
    out: dict = {"runs_folder": str(RUNS), "addendum_sha256": add_sha, "problems": []}
    problems = out["problems"]
    records = {}
    for p in sorted(RUNS.glob("*.json")):
        r = json.loads(p.read_text())
        if r["name"] != p.stem:
            problems.append(f"{p.name}: the name inside is {r['name']}")
        records[p.stem] = r
    splits = json.loads((EVAL / "splits.json").read_text())
    train_part, val_part, test_part = (splits["splits"][TEST][x] for x in ("train", "val", "test"))
    draws_file = splits["few_label_draws"][TEST]
    # ------------------------------------------------------------------ part 1: the records against the rules
    code_now = {"draws": {f: sha256(BUILD / "code" / f) for f in ("fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py")},
                "harness": {f: sha256(EVAL / "code" / f) for f in ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py")}}
    inits = plan["inits"][TEST]
    starts = plan["starts"][TEST]
    expected = {f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}" for v in RATE for k in KS for d in DRAW_NUMBERS for i in inits}
    expected_zero = {f"draws__zero__{TEST}__unet__{i}" for i in starts}
    if set(records) != expected | expected_zero:
        problems.append(f"records that the plan does not have: {sorted(set(records) - expected - expected_zero)}; missing: {sorted((expected | expected_zero) - set(records))}")
    checks = {"records": len(records), "trainings": 0, "readings_with_no_label": 0}
    times = []
    for name, r in records.items():
        if r.get("addendum_sha256") != add_sha:
            problems.append(f"{name}: addendum hash {r.get('addendum_sha256')}")
        if r.get("code_sha256") != code_now:
            problems.append(f"{name}: the code hashes are not those of the files as they lie now")
        if r.get("strict") is not True or r.get("data_source") != "real" or r.get("fine_tuned_weights_kept") is not False:
            problems.append(f"{name}: strict/data_source/weights kept: {r.get('strict')}, {r.get('data_source')}, {r.get('fine_tuned_weights_kept')}")
        if r["scored_ids"] != val_part or [x["sid"] for x in r["per_image"]] != val_part or r["n_test"] != 10:
            problems.append(f"{name}: the scored images are not the validation part")
        if set(r["scored_ids"]) & set(test_part) or set(r["trained_on"]) & set(test_part) or set(r["trained_on"]) & set(val_part):
            problems.append(f"{name}: a test image, or a validation image among the trained")
        if r["parameters"] != 118305 or r["net"] != "unet" or r["threads"] != 1 or r["test_set"] != TEST or r["primary"] != "dice":
            problems.append(f"{name}: network, threads, test or score")
        if r["k"] == 0:
            checks["readings_with_no_label"] += 1
            s = starts[r["init"]]
            if r["threshold"] != s["zero_threshold"] or r["init_weights"]["sha256"] != s["sha256"] or r["init_weights"]["file"] != s["file"] or r["trained_on"] != [] or r["steps"] != 0:
                problems.append(f"{name}: a reading with no label that is not the plan's")
            if r["largest_difference_to_that_record"] != 0.0:
                problems.append(f"{name}: largest difference to its record {r['largest_difference_to_that_record']}")
            continue
        checks["trainings"] += 1
        v, k, d, i = r["variant"], r["k"], r["draw"], r["init"]
        if name != f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}":
            problems.append(f"{name}: the fields inside name another cell")
        if r["steps"] != plan["steps"][str(k)] or r["lr"] != RATE[v] or r["batch"] != 4 or r["crop"] != 64 or r["seed"] != 100 + d or r["n_train"] != k or r["n_select"] != k:
            problems.append(f"{name}: steps, rate, batch, window, seed or number of images: {r['steps']}, {r['lr']}, {r['batch']}, {r['crop']}, {r['seed']}, {r['n_train']}")
        if r["trained_on"] != draws_file[str(k)][d] or r["train_ids"] != draws_file[str(k)][d] or r["trained_on"] != plan["draw_ids"][TEST][str(k)][d] or not set(r["trained_on"]) <= set(train_part):
            problems.append(f"{name}: the trained images are not draw {d} of the splits file")
        if i == "scratch":
            if r["init_weights"] is not None:
                problems.append(f"{name}: a training from scratch with a saved network")
        else:
            s = starts[i]
            w = r["init_weights"]
            if w["sha256"] != s["sha256"] or w["file"] != s["file"] or w["set"] != s["set"] or w["pretraining_seed"] != s["seed"] or w["start"] != i:
                problems.append(f"{name}: the saved network is not the plan's")
        if len(r["losses"]) != r["steps"] or abs(float(np.mean(r["losses"][:20])) - r["loss_first"]) > 1e-6 or abs(float(np.mean(r["losses"][-50:])) - r["loss_last"]) > 1e-6:
            problems.append(f"{name}: the losses do not fit the record")
        if abs(mean([x["dice"] for x in r["per_image"]]) - r["summary"]["dice"]["mean"]) > 1e-12:
            problems.append(f"{name}: the mean Dice is not the mean of the ten images")
        if [x["sid"] for x in r["wider_grid"]["per_image"]] != val_part:
            problems.append(f"{name}: the wider grid scored other images")
        times.append((r["started_utc"], r["ended_utc"], name))
    times.sort()
    checks["first_training_started_utc"] = times[0][0] if times else None
    checks["first_training"] = times[0][2] if times else None
    checks["last_training_ended_utc"] = max(t[1] for t in times) if times else None
    overlaps = [(a[2], b[2]) for a, b in zip(times, times[1:]) if b[0] < a[1]]
    checks["trainings_that_overlap_in_time"] = overlaps
    # within a cell every arm has the same images, seed, steps and rate
    for v in RATE:
        for k in KS:
            for d in DRAW_NUMBERS:
                group = [records[f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}"] for i in inits if f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}" in records]
                keys = {(tuple(g["trained_on"]), g["seed"], g["steps"], g["lr"], g["batch"], g["crop"], tuple(g["scored_ids"]), json.dumps(g["code_sha256"], sort_keys=True)) for g in group}
                if len(keys) != 1:
                    problems.append(f"({v}, k = {k}, draw {d}): the arms differ in more than the start")
    # the order of the blocks: no training of a later block before the end of an earlier one
    order = []
    for b in plan["blocks"]:
        if b.get("kind") == "zero":
            continue
        names = [f"draws__{v}__{TEST}__unet__k{b['k']}__d{d}__{i}" for d in DRAW_NUMBERS for v, i in b["cells"]]
        got = [records[n] for n in names if n in records]
        order.append((b["name"].split(":")[0], min(g["started_utc"] for g in got), max(g["ended_utc"] for g in got), len(got)))
    checks["blocks_first_start_last_end"] = order
    checks["blocks_in_the_order_of_the_plan"] = all(a[2] <= b[1] or a[0] == "a5" for a, b in zip(order, order[1:]))
    zero_times = [(records[n]["started_utc"], records[n]["ended_utc"]) for n in sorted(expected_zero) if n in records]
    checks["block_z_first_start_last_end"] = [min(z[0] for z in zero_times), max(z[1] for z in zero_times)] if zero_times else None
    checks["thresholds_other_on_the_wider_grid"] = [n for n, r in records.items() if r["k"] > 0 and r["wider_grid"]["threshold"] != r["threshold"]]
    out["checks"] = checks

    # ------------------------------------------------------------------ part 2: the numbers of section 4
    def rows(name: str, wide: bool = False) -> list[float]:
        r = records[name]
        per = r["wider_grid"]["per_image"] if wide else r["per_image"]
        return [x["dice"] for x in per]

    def S(i: str, v: str, k: int, d: int, wide: bool = False, leave: int | None = None) -> float:  # noqa: N802
        x = rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}", wide)
        if leave is not None:
            x = x[:leave] + x[leave + 1:]
        return mean(x)

    sets = plan["sets"][TEST]

    def M(members: list[str], v: str, k: int, d: int, wide: bool = False, leave: int | None = None) -> float:  # noqa: N802
        return mean([S(i, v, k, d, wide, leave) for i in members])

    def reading(v: str, k: int, members_u: list[str], members_n: list[str], wide: bool = False) -> dict:
        d_by_draw = [M(members_n, v, k, d, wide) - M(members_u, v, k, d, wide) for d in DRAW_NUMBERS]
        big_d = mean(d_by_draw)
        loo = [mean([M(members_n, v, k, d, wide, leave) - M(members_u, v, k, d, wide, leave) for d in DRAW_NUMBERS]) for leave in range(10)]
        within = {}
        for members in (members_u, members_n):
            for a, b in itertools.combinations(members, 2):
                wd = [S(a, v, k, d, wide) - S(b, v, k, d, wide) for d in DRAW_NUMBERS]
                within[f"{a} minus {b}"] = {"per_draw": wd, "mean": mean(wd)}
        big_w = max(abs(x["mean"]) for x in within.values())
        w_pair = max(within, key=lambda key: abs(within[key]["mean"]))
        singles = {f"{a} minus {b}": mean([S(a, v, k, d, wide) - S(b, v, k, d, wide) for d in DRAW_NUMBERS]) for a in members_n for b in members_u}
        singles_per_draw = [S(a, v, k, d, wide) - S(b, v, k, d, wide) for a in members_n for b in members_u for d in DRAW_NUMBERS]
        c1, c2, c3 = one_sign(d_by_draw), abs(big_d) > big_w, abs(big_d) >= FLOOR
        word = "differ" if (c1 and c2 and c3) else "no difference that can be read"
        return {"D_by_draw": d_by_draw, "D": big_d, "s_D": sd(d_by_draw), "without_one_image": loo, "range_without_one_image": [min(loo), max(loo)],
                "within": within, "W": big_w, "W_pair": w_pair, "singles": singles, "range_of_singles": [min(singles.values()), max(singles.values())],
                "range_of_singles_per_draw": [min(singles_per_draw), max(singles_per_draw)],
                "one_sign": c1, "larger_than_W": c2, "not_under_the_floor": c3, "word": word, "sign": (big_d > 0) - (big_d < 0)}

    def against_scratch(i: str, v: str, k: int) -> dict:
        res = {}
        for wide in (False, True):
            dd = [S(i, v, k, d, wide) - S("scratch", v, k, d, wide) for d in DRAW_NUMBERS]
            m, s = mean(dd), sd(dd)
            word = ("up" if m > 0 else "down") if (one_sign(dd) and abs(m) > s and abs(m) >= FLOOR) else "nothing"
            res["wide" if wide else "harness"] = {"per_draw": dd, "mean": m, "sd": s, "word": word}
        word = res["harness"]["word"] if res["harness"]["word"] == res["wide"]["word"] else "nothing"
        return {**res["harness"], "word_on_the_wider_grid": res["wide"]["word"], "word": word}

    cells = {}
    d0 = {}
    # no label
    z = {i: [x["dice"] for x in records[f"draws__zero__{TEST}__unet__{i}"]["per_image"]] for i in starts}
    zm = {i: mean(x) for i, x in z.items()}
    d0["dice"] = zm
    d0["D_0"] = mean([zm[i] for i in sets["null"]]) - mean([zm[i] for i in sets["U"]])
    d0["singles"] = {f"{a} minus {b}": zm[a] - zm[b] for a in sets["null"] for b in sets["U"]}
    d0["W_0"] = max(abs(zm[a] - zm[b]) for members in (sets["U"], sets["null"]) for a, b in itertools.combinations(members, 2))
    loo0 = []
    for leave in range(10):
        f = lambda i: mean(z[i][:leave] + z[i][leave + 1:])  # noqa: E731
        loo0.append(mean([f(i) for i in sets["null"]]) - mean([f(i) for i in sets["U"]]))
    d0["range_without_one_image"] = [min(loo0), max(loo0)]
    d0["earlier_minus_U"] = mean([zm[i] for i in sets["earlier"]]) - mean([zm[i] for i in sets["U"]])
    d0["earlier_minus_null"] = mean([zm[i] for i in sets["earlier"]]) - mean([zm[i] for i in sets["null"]])
    d0["earlier_within"] = abs(zm[sets["earlier"][0]] - zm[sets["earlier"][1]])
    u0, n0 = [zm[i] for i in sets["U"]], [zm[i] for i in sets["null"]]
    t0 = stats.ttest_ind(n0, u0, equal_var=False)
    d0["welch"] = {"t": float(t0.statistic), "df": float(t0.df), "p": float(t0.pvalue)}
    out["zero_label"] = d0
    for v in RATE:
        for k in KS:
            c: dict = {"variant": v, "k": k}
            c["scores"] = {i: [S(i, v, k, d) for d in DRAW_NUMBERS] for i in inits}
            c["thresholds"] = {i: [records[f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}"]["threshold"] for d in DRAW_NUMBERS] for i in inits}
            rd = reading(v, k, sets["U"], sets["null"])
            rw = reading(v, k, sets["U"], sets["null"], wide=True)
            marks = []
            if rw["word"] != rd["word"]:
                marks.append("OTHER WORD ON THE WIDER GRID")
            loo = rd["without_one_image"]
            if rd["word"] == "differ" and any((abs(x) <= rd["W"]) or (abs(x) < FLOOR) or ((x > 0) - (x < 0)) != rd["sign"] for x in loo):
                marks.append("THIN")
            near_strict = rd["word"] != "differ" and rd["one_sign"] and any(abs(x) > rd["W"] and abs(x) >= FLOOR for x in loo)
            if near_strict:
                marks.append("NEAR")
            rd["marks"] = marks
            c["reading"] = rd
            c["reading_on_the_wider_grid"] = {key: rw[key] for key in ("D", "D_by_draw", "W", "word")}
            c["with_s0_and_s1_alone"] = {key: val for key, val in reading(v, k, sets["U"][:2], sets["null"][:2]).items() if key in ("D", "D_by_draw", "W", "word", "range_without_one_image")}
            c["seed_by_seed"] = {f"null_s{j} minus U_s{j}": {"per_draw": [S(f"null_s{j}", v, k, d) - S(f"U_s{j}", v, k, d) for d in DRAW_NUMBERS]} for j in range(3)}
            for val in c["seed_by_seed"].values():
                val["mean"] = mean(val["per_draw"])
            ptm = {i: mean([S(i, v, k, d) for d in DRAW_NUMBERS]) for i in inits}
            c["per_training_means"] = ptm
            a, b = [ptm[i] for i in sets["null"]], [ptm[i] for i in sets["U"]]
            t = stats.ttest_ind(a, b, equal_var=False)
            c["welch"] = {"t": float(t.statistic), "df": float(t.df), "p": float(t.pvalue)}
            c["rough_count"] = max(1, math.ceil(4.0 * rd["D"] ** 2 / FLOOR**2))
            c["share_left"] = rd["D"] / d0["D_0"]
            c["against_scratch"] = {i: against_scratch(i, v, k) for i in inits if i != "scratch"}
            setwords = {}
            for sname, members in sets.items():
                words = {c["against_scratch"][i]["word"] for i in members}
                setwords[sname] = {"word": words.pop() if len(words) == 1 else "the trainings differ",
                                   "G": mean([M(members, v, k, d) - S("scratch", v, k, d) for d in DRAW_NUMBERS])}
            c["set_against_scratch"] = setwords
            c["hangs_on_the_draw"] = setwords["U"]["word"] != setwords["null"]["word"]
            e = {}
            for other in ("U", "null"):
                dd = [M(sets["earlier"], v, k, d) - M(sets[other], v, k, d) for d in DRAW_NUMBERS]
                e[f"earlier minus {other}"] = {"per_draw": dd, "mean": mean(dd)}
            e["its_two_trainings_apart"] = abs(mean([S(sets["earlier"][0], v, k, d) - S(sets["earlier"][1], v, k, d) for d in DRAW_NUMBERS]))
            c["earlier"] = e
            c["scratch_mean"] = mean([S("scratch", v, k, d) for d in DRAW_NUMBERS])
            c["ceilings"] = [n for n in (f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}" for d in DRAW_NUMBERS for i in inits) if records[n]["output_check"]["ceiling"]]
            # ---------------------------------------------- part 3: looks of the checker's own
            look: dict = {}
            # each training left out (two against three, or three against two)
            lo = {}
            for drop in sets["U"] + sets["null"]:
                mu = [i for i in sets["U"] if i != drop]
                mn = [i for i in sets["null"] if i != drop]
                lo[drop] = mean([M(mn, v, k, d) - M(mu, v, k, d) for d in DRAW_NUMBERS])
            look["D_without_one_training"] = lo
            # each draw of the labelled images left out
            look["D_without_one_draw_of_the_labelled_images"] = {str(dl): mean([x for d, x in zip(DRAW_NUMBERS, rd["D_by_draw"]) if d != dl]) for dl in DRAW_NUMBERS}
            # Welch interval of the difference of the per-training means (three against three)
            va, vb = st.variance(a), st.variance(b)
            se = math.sqrt(va / 3 + vb / 3)
            df = (va / 3 + vb / 3) ** 2 / ((va / 3) ** 2 / 2 + (vb / 3) ** 2 / 2) if se > 0 else float("nan")
            half = float(stats.t.ppf(0.975, df)) * se
            look["welch_interval_95"] = {"se": se, "df": df, "low": rd["D"] - half, "high": rd["D"] + half, "half_width": half}
            # paired by the seed of the pre-training (the same first weights and windows in U and null)
            pd = [c["seed_by_seed"][f"null_s{j} minus U_s{j}"]["mean"] for j in range(3)]
            sep = sd(pd) / math.sqrt(3)
            halfp = float(stats.t.ppf(0.975, 2)) * sep
            look["paired_by_seed"] = {"differences": pd, "se": sep, "low": mean(pd) - halfp, "high": mean(pd) + halfp, "half_width": halfp,
                                      "p": float(stats.ttest_1samp(pd, 0.0).pvalue)}
            # the scatter of ONE training about its set's mean (pooled over the two sets)
            look["sd_between_trainings_of_one_draw"] = math.sqrt((va + vb) / 2)
            # exact permutation of the six trainings into three and three (20 ways)
            six = a + b
            obs = abs(mean(a) - mean(b))
            count = 0
            for pick in itertools.combinations(range(6), 3):
                x = [six[j] for j in pick]
                y = [six[j] for j in range(6) if j not in pick]
                count += abs(mean(x) - mean(y)) >= obs - 1e-15
            look["permutation_p"] = count / 20.0
            # every validation image: the difference between the sets on that image alone
            per_image = []
            for img in range(10):
                vals = []
                for d in DRAW_NUMBERS:
                    n_ = mean([rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}")[img] for i in sets["null"]])
                    u_ = mean([rows(f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}")[img] for i in sets["U"]])
                    vals.append(n_ - u_)
                per_image.append(mean(vals))
            look["D_on_each_validation_image"] = per_image
            look["validation_images_with_null_above_U"] = int(sum(x > 0 for x in per_image))
            # thresholds: are those of the two sets alike?
            thr_u = [records[f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}"]["threshold"] for i in sets["U"] for d in DRAW_NUMBERS]
            thr_n = [records[f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}"]["threshold"] for i in sets["null"] for d in DRAW_NUMBERS]
            look["thresholds"] = {"U": sorted(thr_u), "null": sorted(thr_n), "mean_U": mean(thr_u), "mean_null": mean(thr_n)}
            # the marked share: do the networks of the two sets mark alike?
            pf = lambda i, d: records[f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}"]["summary"]["pred_fraction"]["mean"]  # noqa: E731
            look["pred_fraction"] = {"U": mean([pf(i, d) for i in sets["U"] for d in DRAW_NUMBERS]), "null": mean([pf(i, d) for i in sets["null"] for d in DRAW_NUMBERS]),
                                     "label": records[f"draws__{v}__{TEST}__unet__k{k}__d0__scratch"]["summary"]["label_fraction"]["mean"]}
            # other scores of the record: the same difference on cl_f1 and cldice
            for key in ("cldice", "cl_f1", "cl_f1_t1"):
                f = lambda i, d: records[f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}"]["summary"][key]["mean"]  # noqa: E731, B023
                look[f"D_on_{key}"] = mean([mean([f(i, d) for i in sets["null"]]) - mean([f(i, d) for i in sets["U"]]) for d in DRAW_NUMBERS])
            c["looks_of_the_checker"] = look
            cells[f"{v}|{k}"] = c
    out["cells"] = cells
    after = {}
    for k in KS:
        f, s = cells[f"fast|{k}"]["reading"], cells[f"slow|{k}"]["reading"]
        if f["word"] == "differ" and s["word"] == "differ" and f["sign"] == s["sign"]:
            w = f"the draws differ after {k} labels"
        elif f["word"] != "differ" and s["word"] != "differ":
            w = f"no difference that can be read after {k} labels"
        else:
            w = "it depends on the rate"
        after[str(k)] = w
    out["after_k"] = after
    # the cells of the first test made again
    first = []
    for d in DRAW_NUMBERS:
        for k in KS:
            for v, i, theirs in (("fast", "scratch", "scratch"), ("slow", "earlier_s0", "g1lumen_units_inner")):
                mine = records.get(f"draws__{v}__{TEST}__unet__k{k}__d{d}__{i}")
                p = EVAL / "few_dev" / "runs" / f"fewdev__{TEST}__unet__k{k}__d{d}__{theirs}.json"
                if mine is None or not p.exists():
                    first.append({"cell": f"{v} k{k} d{d} {i}", "found": False, "path": str(p)})
                    continue
                old = json.loads(p.read_text())
                same_rows = mine["per_image"] == old["per_image"] and mine["wider_grid"]["per_image"] == old.get("wider_grid", {}).get("per_image")
                same = (same_rows and mine["threshold"] == old["threshold"] and mine["select_score"] == old["select_score"] and mine["loss_first"] == old["loss_first"]
                        and mine["loss_last"] == old["loss_last"] and mine["steps"] == old["steps"] and mine["lr"] == old["lr"] and mine["seed"] == old["seed"]
                        and mine["trained_on"] == old["trained_on"])
                first.append({"cell": f"{v} k{k} d{d} {i}", "found": True, "same": bool(same), "dice": mine["summary"]["dice"]["mean"], "first_test_dice": old["summary"]["dice"]["mean"],
                              "init_sha_same": (mine["init_weights"] or {}).get("sha256") == (old.get("init_weights") or {}).get("sha256")})
    out["first_test_cells"] = first
    (VERIFY / "work").mkdir(exist_ok=True)
    target = VERIFY / "work" / ("v_tables.json" if RUNS == (BUILD / "runs").resolve() else f"v_tables_{RUNS.parent.name}.json")
    target.write_text(json.dumps(out, indent=1))
    # ------------------------------------------------------------------ print
    print(f"records {checks['records']} ({checks['trainings']} trainings, {checks['readings_with_no_label']} readings); problems: {len(problems)}")
    for p in problems[:20]:
        print("  PROBLEM", p)
    print("first training", checks["first_training_started_utc"], checks["first_training"], "| last end", checks["last_training_ended_utc"], "| block z", checks["block_z_first_start_last_end"])
    print("overlapping trainings:", checks["trainings_that_overlap_in_time"])
    for b in checks["blocks_first_start_last_end"]:
        print("  block", b)
    print("blocks in the order of the plan:", checks["blocks_in_the_order_of_the_plan"], "| thresholds other on the wider grid:", len(checks["thresholds_other_on_the_wider_grid"]))
    print(f"NO LABEL: D_0 {d0['D_0']:+.4f}; singles {min(d0['singles'].values()):+.4f} to {max(d0['singles'].values()):+.4f}; W_0 {d0['W_0']:.4f}; without one image "
          f"{d0['range_without_one_image'][0]:+.4f} to {d0['range_without_one_image'][1]:+.4f}; earlier-U {d0['earlier_minus_U']:+.4f}; earlier-null {d0['earlier_minus_null']:+.4f}; "
          f"earlier within {d0['earlier_within']:.4f}; Welch t {d0['welch']['t']:.2f} df {d0['welch']['df']:.2f} p {d0['welch']['p']:.3f}")
    for key, c in cells.items():
        r = c["reading"]
        print(f"\n{key}: D {r['D']:+.4f} ({', '.join(f'{x:+.4f}' for x in r['D_by_draw'])}; SD {r['s_D']:.4f}); without one image {r['range_without_one_image'][0]:+.4f} to "
              f"{r['range_without_one_image'][1]:+.4f}; W {r['W']:.4f} ({r['W_pair']}); singles {r['range_of_singles'][0]:+.4f} to {r['range_of_singles'][1]:+.4f} "
              f"(per draw {r['range_of_singles_per_draw'][0]:+.4f} to {r['range_of_singles_per_draw'][1]:+.4f}); WORD: {r['word']} (one sign {r['one_sign']}, > W {r['larger_than_W']}, "
              f">= floor {r['not_under_the_floor']}); marks {r['marks']}; wider grid: {c['reading_on_the_wider_grid']['word']} D {c['reading_on_the_wider_grid']['D']:+.4f}")
        print("   within:", "; ".join(f"{n} {x['mean']:+.4f}" for n, x in r["within"].items()))
        w2 = c["with_s0_and_s1_alone"]
        print(f"   s0 and s1 alone: D {w2['D']:+.4f}, W {w2['W']:.4f}, {w2['word']}; seed by seed: " + ", ".join(f"{x['mean']:+.4f}" for x in c["seed_by_seed"].values())
              + f"; Welch t {c['welch']['t']:+.2f} df {c['welch']['df']:.1f} p {c['welch']['p']:.2f}; rough count {c['rough_count']}; share left {c['share_left']:+.2f}")
        print(f"   scratch {c['scratch_mean']:.4f}; " + "; ".join(f"{s} {x['G']:+.4f} {x['word']}" for s, x in c["set_against_scratch"].items()) + f"; hangs on the draw: {c['hangs_on_the_draw']}; "
              + "each: " + ", ".join(f"{i} {x['word']}" for i, x in c["against_scratch"].items()))
        e = c["earlier"]
        print(f"   earlier-U {e['earlier minus U']['mean']:+.4f} ({', '.join(f'{x:+.4f}' for x in e['earlier minus U']['per_draw'])}); earlier-null {e['earlier minus null']['mean']:+.4f} "
              f"({', '.join(f'{x:+.4f}' for x in e['earlier minus null']['per_draw'])}); its two trainings {e['its_two_trainings_apart']:.4f}; ceilings {len(c['ceilings'])}")
        lk = c["looks_of_the_checker"]
        print("   [checker] D without one training: " + ", ".join(f"{n} {x:+.4f}" for n, x in lk["D_without_one_training"].items()))
        print(f"   [checker] D without one draw of the labelled images: " + ", ".join(f"{x:+.4f}" for x in lk["D_without_one_draw_of_the_labelled_images"].values())
              + f"; Welch 95 % interval {lk['welch_interval_95']['low']:+.4f} to {lk['welch_interval_95']['high']:+.4f} (half {lk['welch_interval_95']['half_width']:.4f}, se {lk['welch_interval_95']['se']:.4f}, df {lk['welch_interval_95']['df']:.1f})"
              + f"; paired by seed {lk['paired_by_seed']['low']:+.4f} to {lk['paired_by_seed']['high']:+.4f} (p {lk['paired_by_seed']['p']:.2f}); permutation p {lk['permutation_p']:.2f}; "
              + f"SD between trainings {lk['sd_between_trainings_of_one_draw']:.4f}")
        print(f"   [checker] D on each validation image: " + ", ".join(f"{x:+.4f}" for x in lk["D_on_each_validation_image"]) + f" ({lk['validation_images_with_null_above_U']} of 10 above 0)")
        print(f"   [checker] thresholds U {lk['thresholds']['U']} mean {lk['thresholds']['mean_U']:.3f}; null {lk['thresholds']['null']} mean {lk['thresholds']['mean_null']:.3f}; "
              f"marked share U {lk['pred_fraction']['U']:.4f} null {lk['pred_fraction']['null']:.4f} label {lk['pred_fraction']['label']:.4f}; "
              f"D on clDice {lk['D_on_cldice']:+.4f}, cl-F1 {lk['D_on_cl_f1']:+.4f}, cl-F1 at 1 px {lk['D_on_cl_f1_t1']:+.4f}")
    print("\nAFTER k:", after)
    print("first test cells:", sum(1 for x in first if x.get("same")), "of", len(first), "the same;", [x["cell"] for x in first if not x.get("same")])
    print("written", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
