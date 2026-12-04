"""The tables of the third few-label experiment: results.md and results.json from runs/. No PyTorch.

    python -I -B fe_tables.py

One block per test and k, never a number across tests (no composite score). Every reading is computed here by the
rule that addendum.md fixes (section 4); the rule of one cell is the first test's own function (fd_tables.read_cell,
imported from the unchanged copy of the first test's file):
  4.1  one cell: three paired per-draw differences, one sign, mean above spread, not under the floor, the same on
       the wider grid -> up / down / nothing ("incomplete" without three draws);
  4.3  a SET with two trainings: up / down / nothing if both trainings read so, else "differ";
  4.4  the statement over the two rates: helps / costs / no difference shown / it depends on the rate / it depends
       on the training;
  4.5  a set against another set: every pairing of trainings read by 4.1; the pair by 4.3 and 4.4;
  4.6  over k: carried when the statement holds at two or more k and its opposite at none;
  4.7  beside every reading: per-draw values, the range without one validation image, the marks THIN and NEAR THE
       FLOOR, what two trainings lie apart;
  4.8  the rate effect per arm, and the column CHOSEN ON THE k IMAGES (the rate of every arm chosen by its score on
       its own k training images);
  4.9  every cell of the first test that was made again, against the first test's record.
Only records that carry the SHA-256 of the addendum that lies there now are used; the others are listed.
For ROSE-1 superficial and Giarratano the numbers of the two earlier experiments are read (never written) and set
beside this experiment's, each named by its source; a difference between two experiments is marked with a dagger.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
from fd_tables import carried, mean, read_cell, sd  # noqa: E402  the first test's own functions

RATE = {"fast": "0.002", "slow": "0.0003"}
SCRATCH = fd_plan.SCRATCH
TITLES = {"octa500_3m": "OCTA-500 3 mm: large vessels (Dice on the 10 validation eyes; clean for the project's pictures)",
          "rose1_svc": "ROSE-1 superficial (Dice on the 5 validation images; NOT clean for the project's pictures, marked ‡)",
          "giarratano": "Giarratano (Dice on the 9 validation regions; NOT clean for the project's pictures, marked ‡)"}
SAME = ("threshold", "select_score", "per_image", "summary", "loss_first", "loss_last", "output_check", "wider_grid", "steps", "lr", "seed", "train_ids", "scored_ids")
WORDS = {"up": "helps", "down": "costs"}
PAIR_WORDS = {"up": "a better start", "down": "a worse start"}


def view(rec: dict, source: str = "E3") -> dict:
    p = rec["primary"]
    return {"v": rec["summary"][p]["mean"], "w": rec["wider_grid"]["summary"][p]["mean"], "rows": [r[p] for r in rec["per_image"]], "fit": rec["select_score"],
            "fit_w": rec["wider_grid"]["select_score"], "loss": rec["loss_last"], "thr": rec["threshold"], "thr_w": rec["wider_grid"]["threshold"],
            "marked": rec["summary"]["pred_fraction"]["mean"], "end": bool(rec.get("threshold_at_end_of_grid")), "ceiling": bool(rec["output_check"]["ceiling"]),
            "nothing_marked": rec["output_check"]["pictures_with_nothing_marked"], "lr": rec["lr"], "source": source}


def load_runs(runs: Path, sha: str) -> tuple[dict, dict, list[str]]:
    few, zero, others = {}, {}, []
    for p in sorted(runs.glob(fd_plan.PREFIX + "*.json")):
        try:
            rec = json.loads(p.read_text())
        except (OSError, ValueError):
            others.append(f"{p.name}: cannot be read")
            continue
        if rec.get("addendum_sha256") != sha:
            others.append(f"{p.name}: made under another addendum ({str(rec.get('addendum_sha256'))[:12]})")
        elif rec["stage"] == "zero_shot_equal":
            zero[(rec["test_set"], rec["init"])] = rec
        else:
            few[(rec["variant"], rec["test_set"], rec["k"], rec["draw"], rec["init"])] = rec
    return few, zero, others


def check_record(key: tuple, rec: dict, plan: dict) -> str | None:
    """Why a record is not the cell of the plan that its name says, or None."""
    variant, test, k, draw, init = key
    if key not in fd_plan.cells(plan):
        return "no cell of the plan"
    if rec.get("scored_ids") != plan["scored_ids"][test] or [r["sid"] for r in rec["per_image"]] != plan["scored_ids"][test]:
        return "its scored images are not the validation part the addendum names"
    ids = plan["draw_ids"][test][str(k)][plan["draws"].index(draw)]
    if rec.get("train_ids") != ids or [s.split("_")[-1] for s in rec.get("trained_on", [])] != ids or set(rec["trained_on"]) & set(rec["scored_ids"]):
        return "its training images are not the draw the addendum lists"
    steps, lr = fd_plan.numbers(plan, variant, k, init)
    if (rec["steps"], rec["crop"], rec["batch"], rec["lr"], rec["seed"], rec["threads"], rec["parameters"]) != (steps, plan["window_px"], plan["batch"], lr, plan["seed_base"] + draw, plan["threads"], 118305):
        return "a number of its training is not the plan's"
    if len(rec.get("losses", [])) != steps or rec.get("fine_tuned_weights_kept") is not False:
        return "the loss of every step is not there, or a network was kept"
    if init != SCRATCH and (rec.get("init_weights") or {}).get("sha256") != plan["starts"][test][init]["sha256"]:
        return "it started from another file than the addendum names"
    if init == SCRATCH and rec.get("init_weights") is not None:
        return "a run from scratch names a saved network"
    return None


def difference(a: dict, b: dict, plan: dict, test: str) -> dict:
    """a minus b, paired on the draw: a and b are {draw: view}. The reading of rule 4.1 and what stands beside it (4.7)."""
    draws = [d for d in plan["draws"] if d in a and d in b]
    floor = float(plan["floors"][test])
    ds, dw = [a[d]["v"] - b[d]["v"] for d in draws], [a[d]["w"] - b[d]["w"] for d in draws]
    reading, why = read_cell(ds, dw, floor, len(plan["draws"]))
    out = {"n": len(draws), "per_draw": ds, "per_draw_wide": dw, "reading": reading, "why": why, "mark": "", "floor": floor,
           "sources": sorted({a[d]["source"] for d in draws} | {b[d]["source"] for d in draws})}
    out["dagger"] = len(out["sources"]) > 1
    if not draws:
        return out
    out.update(mean=mean(ds), sd=sd(ds), mean_wide=mean(dw), sd_wide=sd(dw), fit=mean([a[d]["fit"] - b[d]["fit"] for d in draws]),
               loss=mean([a[d]["loss"] - b[d]["loss"] for d in draws]))
    if len(draws) == len(plan["draws"]):
        n = len(a[draws[0]]["rows"])
        loo = [mean([mean([x for i, x in enumerate(a[d]["rows"]) if i != j]) - mean([x for i, x in enumerate(b[d]["rows"]) if i != j]) for d in draws]) for j in range(n)]
        m, s = out["mean"], out["sd"]
        one_sign = all(x > 0 for x in ds) or all(x < 0 for x in ds)
        out["without_one_image"] = [min(loo), max(loo)]
        if reading in ("up", "down") and any(abs(x) < floor or (x > 0) != (m > 0) for x in loo):
            out["mark"] = "THIN"
        if reading == "nothing" and one_sign and abs(m) > s and abs(m) < floor and any(abs(x) >= floor and (x > 0) == (m > 0) for x in loo):
            out["mark"] = "NEAR THE FLOOR"
        out["image_draws_with_the_sign_of_the_mean"] = [sum((x - y > 0) == (m > 0) for d in draws for x, y in zip(a[d]["rows"], b[d]["rows"])), n * len(draws)]
    return out


def combine(readings: list[str]) -> str:
    """Rule 4.3 (and 4.5): what several trainings (or pairings) say together."""
    if not readings or any(r == "incomplete" for r in readings):
        return "incomplete"
    return readings[0] if all(r == readings[0] for r in readings) else "differ"


def statement(fast: str, slow: str, words: dict) -> str:
    """Rule 4.4: the statement over the two rates."""
    if "incomplete" in (fast, slow):
        return "incomplete"
    if "differ" in (fast, slow):
        return "it depends on the training"
    if fast == slow:
        return words.get(fast, "no difference shown")
    return "it depends on the rate"


def chosen(fast: dict, slow: dict) -> dict:
    """Rule 4.8: per draw the run of the rate that scores higher on its own k training images (a tie: 0.0003); for the wider grid by the wider grid's score."""
    out = {}
    for d in fast:
        if d not in slow:
            continue
        pick = fast[d] if fast[d]["fit"] > slow[d]["fit"] else slow[d]
        pick_w = fast[d] if fast[d]["fit_w"] > slow[d]["fit_w"] else slow[d]
        out[d] = {**pick, "w": pick_w["w"], "rate_chosen": "fast" if pick is fast[d] else "slow", "higher_on_validation": "fast" if fast[d]["v"] > slow[d]["v"] else "slow"}
    return out


def earlier(test: str, k: int, init: str, rate: str, plan: dict) -> dict:
    """{draw: view} of an arm from the two EARLIER experiments (read only), for the tables of group d. E1: the first test (scratch at 0.002, a start at 0.0003);
    E2: the second experiment (a start at 0.002 under RATE; scratch at 0.0003 under SLOW; its base scratch is E1's)."""
    out = {}
    for d in plan["draws"]:
        cands = []
        if init == SCRATCH and rate == "fast":  # the second experiment made the first test's run from scratch again (its `base`): where it did, the number is named as its own
            cands.append((fd_paths.SECOND_RUNS / f"fewrate__base__{test}__unet__k{k}__d{d}__{init}.json", "E2"))
        if (init == SCRATCH) == (rate == "fast"):
            cands.append((fd_paths.FIRST_RUNS / f"fewdev__{test}__unet__k{k}__d{d}__{init}.json", "E1"))
        if init != SCRATCH and rate == "fast":
            cands.append((fd_paths.SECOND_RUNS / f"fewrate__rate__{test}__unet__k{k}__d{d}__{init}.json", "E2"))
        if init == SCRATCH and rate == "slow":
            cands.append((fd_paths.SECOND_RUNS / f"fewrate__slow__{test}__unet__k{k}__d{d}__{init}.json", "E2"))
        for path, src in cands:
            if path.exists():
                out[d] = view(json.loads(path.read_text()), src)
                break
    return out


def build(runs: Path | None = None, addendum: Path | None = None) -> dict:
    runs = fd_paths.RUNS if runs is None else Path(runs)
    plan, sha = fd_plan.load(addendum)
    few, zero, others = load_runs(runs, sha)
    problems = [f"{fd_plan.record_name(dict(zip(('variant', 'test', 'k', 'draw', 'init'), key)))}: {why}" for key, rec in few.items() if (why := check_record(key, rec, plan))]
    for key, rec in few.items():
        v = view(rec)
        if abs(mean(v["rows"]) - v["v"]) > 1e-12:
            problems.append(f"{key}: the mean of its per-image scores is not its summary")
    versions = sorted({json.dumps(r["code_sha256"], sort_keys=True) for r in list(few.values()) + list(zero.values())})
    doc = {"addendum_sha256": sha, "written_utc": fd_machine.utc(), "n_trainings": len(few), "n_readings": len(zero), "n_planned": len(fd_plan.cells(plan)),
           "records_of_another_addendum": others, "problems": problems, "versions_of_the_code": len(versions), "tests": {}}

    def arm(test: str, k: int, rate: str, init: str, with_earlier: bool = False) -> dict:
        out = {d: view(few[(rate, test, k, d, init)]) for d in plan["draws"] if (rate, test, k, d, init) in few}
        if with_earlier and len(out) < len(plan["draws"]):
            old = earlier(test, k, init, rate, plan)
            out = {**old, **out} if len(old) == len(plan["draws"]) and not out else out
        return out

    for test in plan["tests"]:
        starts = plan["starts"][test]
        sets = plan["sets"][test]
        tdoc = {"title": TITLES[test], "zero": {}, "k": {}, "identity": [], "group_d": {}}
        for init, st in starts.items():
            if (test, init) in zero:
                z = zero[(test, init)]
                first = fd_paths.FIRST_RUNS / f"fewdev__zero__{test}__unet__{init}.json"
                same_first = None
                if st["training"] == 1 and first.exists():
                    f = json.loads(first.read_text())
                    same_first = f["per_image"] == z["per_image"] and f["threshold"] == z["threshold"]
                tdoc["zero"][init] = {"score": z["summary"][z["primary"]]["mean"], "threshold": z["threshold"], "end_of_grid": z["threshold_at_end_of_grid"], "rows": [r[z["primary"]] for r in z["per_image"]],
                                      "largest_difference_to_its_own_record": z["largest_difference_to_that_record"], "the_first_tests_reading_again": same_first,
                                      "marked": z["summary"]["pred_fraction"]["mean"], "ceiling": z["output_check"]["ceiling"]}
        for k in (1, 5, 20):
            kd: dict = {"arms": {}, "vs_scratch": {}, "sets": {}, "pairs": [], "rate_effect": {}, "parts": {}, "chosen_counts": {}}
            arms = {(r, i): arm(test, k, r, i) for r in RATE for i in plan["inits"][test]}
            if not any(arms.values()):
                continue
            for (r, i), a in arms.items():
                if a:
                    vs = [a[d]["v"] for d in sorted(a)]
                    kd["arms"].setdefault(i, {})[r] = {
                        "n": len(a), "per_draw": vs, "mean": mean(vs), "sd": sd(vs), "mean_wide": mean([a[d]["w"] for d in sorted(a)]),
                        "thresholds": [a[d]["thr"] for d in sorted(a)], "thresholds_wide": [a[d]["thr_w"] for d in sorted(a)], "fit": mean([a[d]["fit"] for d in sorted(a)]),
                        "end_loss": mean([a[d]["loss"] for d in sorted(a)]), "marked": mean([a[d]["marked"] for d in sorted(a)]), "threshold_at_end_of_grid": sum(a[d]["end"] for d in a),
                        "ceilings": sum(a[d]["ceiling"] for d in a), "pictures_with_nothing_marked": sum(a[d]["nothing_marked"] for d in a)}
            ch = {i: chosen(arms[("fast", i)], arms[("slow", i)]) for i in plan["inits"][test]}
            for i in plan["inits"][test]:
                if ch[i]:
                    kd["chosen_counts"][i] = {"draws": len(ch[i]), "chose_0.002": sum(c["rate_chosen"] == "fast" for c in ch[i].values()),
                                              "chosen_rate_is_the_higher_on_validation": sum(c["rate_chosen"] == c["higher_on_validation"] for c in ch[i].values()),
                                              "higher_on_validation_is_0.002": sum(c["higher_on_validation"] == "fast" for c in ch[i].values())}
                if arms[("fast", i)] or arms[("slow", i)]:
                    kd["rate_effect"][i] = difference(arms[("fast", i)], arms[("slow", i)], plan, test)
            for i in starts:
                row = {r: difference(arms[(r, i)], arms[(r, SCRATCH)], plan, test) for r in RATE}
                row["chosen"] = difference(ch[i], ch[SCRATCH], plan, test)
                if starts[i]["training"] == 1 and i != "kreitnerstroke":
                    row["first_test_unequal"] = difference(arms[("slow", i)], arms[("fast", SCRATCH)], plan, test)
                    slow_part, rate_part = row["slow"], kd["rate_effect"].get(SCRATCH, {})
                    if row["first_test_unequal"]["n"] == 3 and slow_part["n"] == 3 and rate_part.get("n") == 3:
                        kd["parts"][i] = {"unequal": row["first_test_unequal"]["mean"], "start_minus_scratch_both_slow": slow_part["mean"], "scratch_slow_minus_scratch_fast": -rate_part["mean"],
                                          "per_draw_sum_is_exact": all(abs(u - (s_ - e)) < 1e-12 for u, s_, e in zip(row["first_test_unequal"]["per_draw"], slow_part["per_draw"], rate_part["per_draw"]))}
                kd["vs_scratch"][i] = row
            for sname, members in sets.items():
                srow = {"trainings": members, "one_training": len(members) == 1}
                for r in ("fast", "slow", "chosen"):
                    srow[r] = combine([kd["vs_scratch"][m][r]["reading"] for m in members])
                    srow[r + "_marks"] = sorted({kd["vs_scratch"][m][r]["mark"] for m in members} - {""})
                    srow[r + "_means"] = [kd["vs_scratch"][m][r].get("mean") if kd["vs_scratch"][m][r]["n"] == len(plan["draws"]) else None for m in members]  # a mean of fewer than three draws is not shown as a mean
                srow["statement"] = statement(srow["fast"], srow["slow"], WORDS)
                if len(members) == 2:
                    srow["apart"] = {r: difference(arms[(r, members[0])], arms[(r, members[1])], plan, test) for r in RATE}
                    if all(m in tdoc["zero"] for m in members):
                        srow["apart_before_any_label"] = tdoc["zero"][members[0]]["score"] - tdoc["zero"][members[1]]["score"]
                if srow["statement"] == "helps":
                    means = [x for r in ("fast", "slow") for x in srow[r + "_means"]]
                    srow["labels_or_time"] = ("speaks for better use of labels (rule 7)" if k == 20 or min(means) > plan["well_above"][test]
                                              else "no more than a saving of training time can be read (rule 7)")
                kd["sets"][sname] = srow
            for a_set, b_set in plan["set_pairs"][test]:
                prow = {"a": a_set, "b": b_set, "pairings": {}}
                for r in RATE:
                    prow["pairings"][r] = [{"a": ai, "b": bi, **difference(arms[(r, ai)], arms[(r, bi)], plan, test)} for ai in sets[a_set] for bi in sets[b_set]]
                    prow[r] = combine([p["reading"] for p in prow["pairings"][r]])
                    prow[r + "_marks"] = sorted({p["mark"] for p in prow["pairings"][r]} - {""})
                prow["statement"] = statement(prow["fast"], prow["slow"], PAIR_WORDS)
                kd["pairs"].append(prow)
            for (r, i), a in arms.items():  # rule 4.9: the first test's cells made again
                if (r == "fast" and i == SCRATCH) or (r == "slow" and i in starts and starts[i]["training"] == 1 and i != "kreitnerstroke"):
                    for d in sorted(a):
                        first = fd_paths.FIRST_RUNS / f"fewdev__{test}__unet__k{k}__d{d}__{i}.json"
                        if first.exists():
                            f, mine = json.loads(first.read_text()), few[(r, test, k, d, i)]
                            differ = [x for x in SAME if f.get(x) != mine.get(x)]
                            tdoc["identity"].append({"k": k, "draw": d, "init": i, "rate": RATE[r], "identical": not differ, "fields_that_differ": differ,
                                                     "dice_here": mine["summary"]["dice"]["mean"], "dice_first_test": f["summary"]["dice"]["mean"]})
            tdoc["k"][str(k)] = kd
        over = {"sets": {}, "pairs": {}}
        ks = sorted(tdoc["k"], key=int)
        to = lambda s: {"helps": "up", "costs": "down", "a better start": "up", "a worse start": "down"}.get(s, "nothing")  # noqa: E731
        for sname in sets:
            st = {k: tdoc["k"][k]["sets"][sname]["statement"] for k in ks}
            over["sets"][sname] = {"statements": st, "carried": carried([to(s) for s in st.values()]) if all(s != "incomplete" for s in st.values()) and len(st) == 3 else "incomplete",
                                   **{f"carried_at_{RATE[r]}": carried([tdoc["k"][k]["sets"][sname][r] if tdoc["k"][k]["sets"][sname][r] in ("up", "down") else "nothing" for k in ks])
                                      if len(ks) == 3 and all(tdoc["k"][k]["sets"][sname][r] != "incomplete" for k in ks) else "incomplete" for r in RATE}}
        for n, (a_set, b_set) in enumerate(plan["set_pairs"][test]):
            st = {k: tdoc["k"][k]["pairs"][n]["statement"] for k in ks}
            over["pairs"][f"{a_set} minus {b_set}"] = {"statements": st, "carried": carried([to(s) for s in st.values()]) if all(s != "incomplete" for s in st.values()) and len(st) == 3 else "incomplete",
                                                       **{f"carried_at_{RATE[r]}": carried([tdoc["k"][k]["pairs"][n][r] if tdoc["k"][k]["pairs"][n][r] in ("up", "down") else "nothing" for k in ks])
                                                          if len(ks) == 3 and all(tdoc["k"][k]["pairs"][n][r] != "incomplete" for k in ks) else "incomplete" for r in RATE}}
        tdoc["over_k"] = over
        if test in plan["not_clean_for_the_projects_pictures"]:  # group d: this experiment's cells beside the earlier experiments' numbers
            for k in (1, 5, 20):
                g: dict = {"arms": {}, "vs_scratch": {}, "rate_effect": {}}
                both = {(r, i): arm(test, k, r, i, with_earlier=True) for r in RATE for i in plan["inits"][test]}
                for (r, i), a in both.items():
                    if len(a) == 3:
                        g["arms"].setdefault(i, {})[r] = {"mean": mean([a[d]["v"] for d in a]), "per_draw": [a[d]["v"] for d in sorted(a)], "source": sorted({a[d]["source"] for d in a})}
                for i in plan["inits"][test]:
                    if len(both[("fast", i)]) == 3 and len(both[("slow", i)]) == 3:
                        g["rate_effect"][i] = difference(both[("fast", i)], both[("slow", i)], plan, test)
                    if i != SCRATCH:
                        g["vs_scratch"][i] = {r: difference(both[(r, i)], both[(r, SCRATCH)], plan, test) for r in RATE}
                        g["vs_scratch"][i]["first_test_unequal"] = difference(both[("slow", i)], both[("fast", SCRATCH)], plan, test)
                        g["vs_scratch"][i]["statement_if_read"] = statement(g["vs_scratch"][i]["fast"]["reading"], g["vs_scratch"][i]["slow"]["reading"], WORDS)
                tdoc["group_d"][str(k)] = g
        doc["tests"][test] = tdoc
    return doc


def f4(x: float | None, signed: bool = True) -> str:
    return "–" if x is None else (f"{x:+.4f}" if signed else f"{x:.4f}")


def per(xs: list[float], signed: bool = True) -> str:
    return " / ".join(f4(x, signed) for x in xs)


def cell(d: dict, short: bool = False) -> str:
    """One difference as a table cell: mean ± SD (per draw) [without one image] -> reading, mark."""
    if not d or d.get("n", 0) == 0:
        return "not run"
    if d["reading"] == "incomplete":
        return f"{d['n']} of 3 draws: {per(d['per_draw'])}"
    dag = " †" if d.get("dagger") else ""
    core = f"{f4(d['mean'])} ± {d['sd']:.4f}"
    if not short:
        core += f" ({per(d['per_draw'])})"
        if "without_one_image" in d:
            core += f" [{f4(d['without_one_image'][0])} to {f4(d['without_one_image'][1])}]"
    word = d["reading"] if d["reading"] == "nothing" else f"**{d['reading']}**"
    return f"{core} → {word}{dag}" + (f", {d['mark']}" if d["mark"] else "") + (f" ({d['why']})" if d["reading"] == "nothing" and not short and d["why"] else "")


def name(init: str, plan: dict, test: str) -> str:
    if init == SCRATCH:
        return "from scratch"
    st = plan["starts"][test][init]
    mark = " ‡" if test in plan["not_clean_for_the_projects_pictures"] and st["set"] in plan["project_sets"][test] else ""
    two = len(plan["sets"][test][st["set"]]) == 2
    return f"`{st['set']}`{mark}" + (f", training {st['training']}" if two else "")


def read_word(r: str) -> str:
    return {"differ": "**the two trainings differ**", "up": "**up**", "down": "**down**"}.get(r, r)


def markdown(doc: dict, plan: dict) -> str:
    L = ["# The third few-label experiment: both arms at the same rate. Tables", "",
         f"Written {doc['written_utc']} UTC by `code/fe_tables.py` from {doc['n_trainings']} of {doc['n_planned']} planned trainings and {doc['n_readings']} readings before any label; "
         f"addendum SHA-256 `{doc['addendum_sha256']}`; {doc['versions_of_the_code']} version(s) of the code among the records. A point is 0.01 of a score. No composite score: every table is one test and one k.", "",
         "How to read a cell: mean ± SD over the three draws (draw 0 / 1 / 2) [the range of the mean when one validation image is left out] → the reading by the rule of the addendum (4.1). "
         "THIN: an up or down that falls under the floor, or changes sign, without one image. NEAR THE FLOOR: a nothing with one sign and a mean above the spread that reaches the floor without one image. "
         "Validation parts only; no test part was opened, read, listed or scored.", ""]
    if doc["problems"] or doc["records_of_another_addendum"]:
        L += ["**PROBLEMS**", ""] + [f"- {p}" for p in doc["problems"] + doc["records_of_another_addendum"]] + [""]
    else:
        L += ["Every record is a cell of the plan with the plan's images, steps, rate, seed and saved network; none was made under another addendum.", ""]
    for test, t in doc["tests"].items():
        if not t["k"] and not t["zero"]:
            continue
        L += [f"## {t['title']}", ""]
        if t["zero"]:
            L += ["### Before any real label (k = 0): each saved network on the validation part, at the threshold of its own record", "",
                  "| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |", "|---|---|---|---|---|---|"]
            for init, z in t["zero"].items():
                L.append(f"| {name(init, plan, test)} | {z['score']:.4f} | {z['threshold']}{' (END OF GRID)' if z['end_of_grid'] else ''} | {z['marked']:.3f} | {z['largest_difference_to_its_own_record']:.1g} | "
                         f"{'–' if z['the_first_tests_reading_again'] is None else 'yes' if z['the_first_tests_reading_again'] else 'NO'} |")
            L.append("")
        for k, kd in t["k"].items():
            L += [f"### k = {k}", "", "Scores (mean ± SD over the draws; draw 0 / 1 / 2):", "",
                  "| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |", "|---|---|---|---|---|---|---|"]
            for init, a in kd["arms"].items():
                fs = [a.get(r) for r in ("fast", "slow")]
                sc = [f"{x['mean']:.4f} ± {x['sd']:.4f} ({per(x['per_draw'], False)})" + ("" if x["n"] == 3 else f" [{x['n']} of 3 draws]") if x else "not run" for x in fs]
                thr = " ; ".join(" / ".join(str(v) for v in x["thresholds"]) + (" (end of grid: " + str(x["threshold_at_end_of_grid"]) + ")" if x["threshold_at_end_of_grid"] else "") if x else "–" for x in fs)
                L.append(f"| {name(init, plan, test)} | {sc[0]} | {sc[1]} | {thr} | " + " / ".join(f"{x['fit']:.4f}" if x else "–" for x in fs) + " | " + " / ".join(f"{x['end_loss']:.4f}" if x else "–" for x in fs)
                         + " | " + " / ".join(f"{x['marked']:.3f}" if x else "–" for x in fs) + " |")
            bad = [(name(i, plan, test), r, a[r]) for i, a in kd["arms"].items() for r in a if a[r]["ceilings"] or a[r]["pictures_with_nothing_marked"]]
            L += [""] + [f"- {n_} at {RATE[r]}: {x['ceilings']} run(s) with a ceiling of the output, {x['pictures_with_nothing_marked']} validation picture(s) with nothing marked (scores stand as measured)." for n_, r, x in bad] + ([""] if bad else [])
            if kd["vs_scratch"]:
                L += ["A saved network minus training from scratch, paired on the draw:", "",
                      "| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |", "|---|---|---|---|---|"]
                for init, row in kd["vs_scratch"].items():
                    L.append(f"| {name(init, plan, test)} | {cell(row['fast'])} | {cell(row['slow'])} | {cell(row['first_test_unequal']) if 'first_test_unequal' in row else '–'} | {cell(row['chosen'], short=True)} |")
                L += ["", "What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):", "",
                      "| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |", "|---|---|---|---|---|---|---|---|"]
                for sname, s in kd["sets"].items():
                    mk = lambda r: (" (" + ", ".join(s[r + "_marks"]) + ")" if s[r + "_marks"] else "")  # noqa: E731
                    means = lambda r: " (" + " ; ".join(f4(x) for x in s[r + "_means"]) + ")"  # noqa: E731
                    ap = s.get("apart")
                    apart = [f"{f4(ap[r]['mean'])} ± {ap[r]['sd']:.4f} ({per(ap[r]['per_draw'])})" if ap and ap[r]["n"] == 3 else ("one training" if s["one_training"] else "not run") for r in ("fast", "slow")]
                    stt = s["statement"] + (f"; {s['labels_or_time']}" if "labels_or_time" in s else "") + (" (ONE TRAINING)" if s["one_training"] else "")
                    L.append(f"| {name(s['trainings'][0], plan, test).split(',')[0]} | {read_word(s['fast'])}{means('fast')}{mk('fast')} | {read_word(s['slow'])}{means('slow')}{mk('slow')} | **{stt}** | "
                             f"{read_word(s['chosen'])}{means('chosen')} | {apart[0]} | {apart[1]} | {f4(s.get('apart_before_any_label'))} |")
                L.append("")
            if kd["rate_effect"]:
                L += ["The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:", "",
                      "| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |", "|---|---|---|---|---|"]
                for init, d in kd["rate_effect"].items():
                    c = kd["chosen_counts"].get(init)
                    L.append(f"| {name(init, plan, test)} | {cell(d)} | " + (f"{c['chose_0.002']} of {c['draws']} | {c['chosen_rate_is_the_higher_on_validation']} of {c['draws']} | {c['higher_on_validation_is_0.002']} of {c['draws']} |" if c else "– | – | – |"))
                L.append("")
            if kd["parts"]:
                L += ["The first test's unequal difference in its two parts (a description; the sum is exact per draw):", "",
                      "| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |", "|---|---|---|---|"]
                for init, p in kd["parts"].items():
                    L.append(f"| {name(init, plan, test)} | {f4(p['unequal'])} | {f4(p['start_minus_scratch_both_slow'])} | {f4(p['scratch_slow_minus_scratch_fast'])} |")
                L.append("")
            if kd["pairs"] and any(p["fast"] != "incomplete" or p["slow"] != "incomplete" for p in kd["pairs"]):
                L += ["One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):", "",
                      "| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |", "|---|---|---|---|---|---|"]
                for p in kd["pairs"]:
                    if p["fast"] == "incomplete" and p["slow"] == "incomplete":
                        continue
                    pr = lambda r: " ; ".join(cell(x, short=True) for x in p["pairings"][r] if x["n"])  # noqa: E731
                    mk = lambda r: (" (" + ", ".join(p[r + "_marks"]) + ")" if p[r + "_marks"] else "")  # noqa: E731
                    L.append(f"| `{p['a']}` minus `{p['b']}` | {pr('fast') or 'not run'} | {read_word(p['fast'])}{mk('fast')} | {pr('slow') or 'not run'} | {read_word(p['slow'])}{mk('slow')} | **{p['statement']}** |")
                L.append("")
        if len(t["k"]) == 3:
            o = t["over_k"]
            L += ["### Over k (4.6)", "", "| set against scratch | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |", "|---|---|---|---|---|---|---|"]
            for sname, s in o["sets"].items():
                L.append(f"| `{sname}` | " + " | ".join(s["statements"].get(k, "–") for k in ("1", "5", "20")) + f" | {s['carried']} | {s['carried_at_0.002']} | {s['carried_at_0.0003']} |")
            L += ["", "| a minus b | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |", "|---|---|---|---|---|---|---|"]
            for pname, s in o["pairs"].items():
                L.append(f"| {pname} | " + " | ".join(s["statements"].get(k, "–") for k in ("1", "5", "20")) + f" | {s['carried']} | {s['carried_at_0.002']} | {s['carried_at_0.0003']} |")
            L.append("")
        if t["identity"]:
            same = sum(x["identical"] for x in t["identity"])
            L += ["### The first test's cells made again (4.9)", "", f"{same} of {len(t['identity'])} cells that the first test also holds (scratch at 0.002; the first training of a start at 0.0003) are the first test's records again, "
                  f"field for field ({', '.join(SAME)})." + ("" if same == len(t["identity"]) else " NOT IDENTICAL: " + "; ".join(f"k = {x['k']}, draw {x['draw']}, {x['init']}: {x['fields_that_differ']}" for x in t["identity"] if not x["identical"])), ""]
        for k, g in t["group_d"].items():
            if not g["arms"]:
                continue
            L += [f"### Start by rate, k = {k}: this experiment (E3) beside the first test (E1) and the second experiment (E2)", "",
                  "A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).", "",
                  "| | " + " | ".join(name(i, plan, test) for i in g["arms"]) + " |", "|---|" + "---|" * len(g["arms"])]
            for r in ("slow", "fast"):
                L.append(f"| validation Dice at {RATE[r]} | " + " | ".join(f"{a[r]['mean']:.4f} ({'+'.join(a[r]['source'])})" if r in a else "not run" for a in g["arms"].values()) + " |")
            L.append("| what the higher rate gives | " + " | ".join(cell(g["rate_effect"][i], short=True) if i in g["rate_effect"] else "–" for i in g["arms"]) + " |")
            for r in ("slow", "fast"):
                L.append(f"| start minus scratch, both at {RATE[r]} | – | " + " | ".join(cell(g["vs_scratch"][i][r], short=True) if i in g["vs_scratch"] else "–" for i in g["arms"] if i != SCRATCH) + " |")
            L.append("| the first test's difference (0.0003 against 0.002) | – | " + " | ".join(cell(g["vs_scratch"][i]["first_test_unequal"], short=True) if i in g["vs_scratch"] else "–" for i in g["arms"] if i != SCRATCH) + " |")
            L.append("| statement, if both readings are read | – | " + " | ".join(g["vs_scratch"][i]["statement_if_read"] if i in g["vs_scratch"] else "–" for i in g["arms"] if i != SCRATCH) + " |")
            L.append("")
    return "\n".join(L) + "\n"


def write(doc: dict | None = None) -> dict:
    plan, _ = fd_plan.load()
    doc = build() if doc is None else doc
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    fd_paths.RESULTS_MD.write_text(markdown(doc, plan))
    return doc


if __name__ == "__main__":
    d = write()
    print(f"{fd_machine.utc()} tables written: {d['n_trainings']} of {d['n_planned']} trainings, {d['n_readings']} readings, {len(d['problems'])} problems; {fd_paths.RESULTS_MD}")
