"""The tables of the few-label test in its development form: results.md and results.json from runs/. No PyTorch.

    python -I -B fd_tables.py

One block per test, never a number across tests (no composite score). Per test:
  1. the score of every start: before any real label (zero-shot) and after k labels, mean and SD over the draws
     with the three per-draw values;
  2. the PAIRED difference of every pre-trained start to scratch on the same draw (same k images, same seed):
     mean, SD over the draws, the three per-draw values, and the reading by the rule of the addendum;
  3. every pair of pre-trained starts, a minus b on the same draw, the same way;
  4. both again with the wider threshold grid;
  5. what stands beside the score: thresholds (and when one sits at an end of the grid), marked fractions,
     further scores, and the check of every network's output for a ceiling.

Only records that carry the SHA-256 of the addendum that lies there now are used; the others are listed.

THE READING OF A CELL is computed here by the rule that addendum.md fixes (section "How a result is read"), from
the three per-draw differences d of a pair on one test and one k, m their mean, s their standard deviation (n - 1):
  "up" / "down"   all three d have the sign of m, AND |m| > s, AND |m| >= the floor of the pair (0.010 for Dice,
                  0.030 for cl-F1@3), AND the same three conditions hold, with the same sign, for the wider grid
  "nothing"       otherwise
  "not read"      a pair that the addendum takes out of the reading (its floor is null)
  "incomplete"    not all draws of the plan have a record for both starts
A pair is CARRIED on a test when its cells read the same direction at two or more k and the other direction at none.
A network whose output has a CEILING (fd_core.output_check), and a run that marks nothing on a validation picture, are
named above the table of their test and marked in their cells; their scores stand as measured (addendum, rule 5).
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402

TITLES = {
    "giarratano": "Giarratano: every visible vessel (Dice)",
    "octa500_3m": "OCTA-500 3 mm: large vessels (Dice)",
    "rose1_svc": "ROSE-1 superficial: thick vessels as pixels and thin ones as lines (Dice)",
    "rose1_dvc": "ROSE-1 deep: centre lines around the avascular zone (cl-F1 within 3 px)",
}
SCORE_NAMES = {"dice": "Dice", "cl_f1": "cl-F1@3"}
ROLE_WORDS = {"scratch": "from scratch", "nullcurves": "NULL SET `nullcurves` (random curves, no anatomy)", "kreitner": "earlier simulator `kreitner` (Kreitner et al. 2024)"}
NOT_CLEAN = ("giarratano", "rose1_svc", "rose1_dvc")  # coordinator's note of 01:33 UTC, 4 December; transfer/verify.md, section 6, point 4
NOT_CLEAN_TEXT = ("The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted "
                  "on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation "
                  "parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this "
                  "set stands under that.")
BESIDE = {"dice": ("cldice", "cl_f1_t1", "pred_fraction", "label_fraction"), "cl_f1": ("cl_recall", "cl_precision", "zone_cl_f1", "cl_recall_t1", "zone_pred_fraction", "pred_fraction", "label_fraction")}
BESIDE_NAMES = {"cldice": "clDice", "cl_f1_t1": "cl-F1@1", "pred_fraction": "marked", "label_fraction": "labelled", "cl_recall": "cl-rec@3", "cl_precision": "cl-prec@3",
                "zone_cl_f1": "cl-F1@3 in zone", "cl_recall_t1": "cl-rec@1", "zone_pred_fraction": "marked in zone"}


def mean(xs: list[float]) -> float:
    return float(statistics.fmean(xs))


def sd(xs: list[float]) -> float:
    return float(statistics.stdev(xs)) if len(xs) > 1 else 0.0


def one_grid(ds: list[float], floor: float) -> str:
    """The rule of one cell on one grid: one sign in every draw, a mean above the spread and not under the floor."""
    m, s = mean(ds), sd(ds)
    one_sign = all(d > 0 for d in ds) or all(d < 0 for d in ds)
    if one_sign and abs(m) > s and abs(m) >= floor:
        return "up" if m > 0 else "down"
    return "nothing"


def read_cell(ds: list[float], ds_wide: list[float], floor: float | None, n_planned: int) -> tuple[str, str]:
    """(reading, why) of one cell: the rule of the addendum."""
    if len(ds) < n_planned:
        return "incomplete", f"{len(ds)} of {n_planned} draws"
    if floor is None:
        return "not read", "the addendum takes this pair out of the reading"
    first = one_grid(ds, floor)
    if first == "nothing":
        m, s = mean(ds), sd(ds)
        one_sign = all(d > 0 for d in ds) or all(d < 0 for d in ds)
        why = "the draws do not agree in sign" if not one_sign else "the mean is not above the spread over the draws" if abs(m) <= s else f"the mean is under the floor of {floor:.3f}"
        return "nothing", why
    if len(ds_wide) < n_planned or one_grid(ds_wide, floor) != first:
        return "nothing", "it does not hold with the wider grid"
    return first, ""


def carried(readings: list[str]) -> str:
    if readings and all(r == "not read" for r in readings):
        return "not read"
    ups, downs = readings.count("up"), readings.count("down")
    if ups >= 2 and downs == 0:
        return "carried, up"
    if downs >= 2 and ups == 0:
        return "carried, down"
    if ups and downs:
        return "no: the direction changes with k"
    if ups or downs:
        return "at one k only"
    return "nothing"


def load_records(runs: Path, sha: str) -> tuple[list[dict], list[str]]:
    used, others = [], []
    for p in sorted(runs.glob("fewdev__*.json")):
        try:
            rec = json.loads(p.read_text())
        except (OSError, ValueError):
            others.append(f"{p.name}: cannot be read")
            continue
        if rec.get("addendum_sha256") != sha:
            others.append(f"{p.name}: made under another addendum ({str(rec.get('addendum_sha256'))[:12]})")
            continue
        used.append(rec)
    return used, others


def check_record(rec: dict, plan: dict) -> str | None:
    """Why a record is not a cell of the plan as the addendum fixes it, or None."""
    test, init = rec.get("test_set"), rec.get("init")
    if test not in plan["tests"] or init not in plan["inits"][test]:
        return "not a test or start of the plan"
    if rec.get("scored_ids") != plan["scored_ids"][test] or [r["sid"] for r in rec["per_image"]] != plan["scored_ids"][test]:
        return "its scored images are not the validation part the addendum names"
    if rec["stage"] == "zero_shot_dev":
        return None if rec["threshold"] == plan["zero_shot_threshold"][test][init] else "its threshold is not the one the addendum names"
    k, draw = rec.get("k"), rec.get("draw")
    if k not in plan["ks"][test] or draw not in plan["draws"]:
        return "not a k or draw of the plan"
    ids = plan["draw_ids"][test][str(k)][plan["draws"].index(draw)]
    if rec.get("train_ids") != ids or [s.split("_")[-1] for s in rec.get("trained_on", [])] != ids:
        return "its training images are not the draw the addendum lists"
    if set(rec["trained_on"]) & set(rec["scored_ids"]):
        return "an image is both trained on and scored"
    want_lr = plan["lr_scratch"] if init == fd_plan.SCRATCH else plan["lr_finetune"]
    if (rec["steps"], rec["crop"], rec["batch"], rec["lr"], rec["seed"], rec["threads"]) != (plan["steps"][str(k)], plan["window_px"], plan["batch"], want_lr,
                                                                                                plan["seed_base"] + draw, plan["threads"]):
        return "a number of its training is not the plan's"
    if init != fd_plan.SCRATCH and (rec.get("init_weights") or {}).get("sha256") != plan["weights_sha256"][test][init]:
        return "it started from another file than the addendum names"
    return None


def build(runs: Path | None = None, addendum: Path | None = None) -> dict:
    runs = fd_paths.RUNS if runs is None else Path(runs)
    plan, sha = fd_plan.load(addendum)
    records, others = load_records(runs, sha)
    n_draws = len(plan["draws"])
    planned = fd_plan.jobs(plan)
    doc: dict = {"written_utc": fd_machine.utc(), "addendum_sha256": sha, "runs": str(runs), "records_not_used": others, "tests": {},
                 "jobs_planned": len(planned), "note": "development form: scored on the real VALIDATION parts alone; no test image; no composite score"}
    few: dict = {}
    zero: dict = {}
    codes = set()
    for rec in records:
        why = check_record(rec, plan)
        if why is not None:
            others.append(f"{rec['name']}: {why}")
            continue
        codes.add(json.dumps(rec.get("code_sha256"), sort_keys=True))
        if rec["stage"] == "zero_shot_dev":
            zero[(rec["test_set"], rec["init"])] = rec
        else:
            few[(rec["test_set"], rec["init"], rec["k"], rec["draw"])] = rec
    doc["jobs_with_a_record"] = len(few) + len(zero)
    doc["versions_of_the_code_among_the_records"] = len(codes)
    for test in plan["tests"]:
        primary = plan["primary"][test]
        inits = plan["inits"][test]
        block: dict = {"primary": primary, "scored_ids": plan["scored_ids"][test], "n_scored": len(plan["scored_ids"][test]), "ks": plan["ks"][test], "inits": inits,
                       "zero_shot": {}, "scores": [], "to_scratch": [], "pairs": [], "flags": []}

        def value(rec: dict, wide: bool = False, key: str | None = None) -> float:
            summary = rec["wider_grid"]["summary"] if wide else rec["summary"]
            return float(summary[key or primary]["mean"])  # noqa: B023

        for init in inits:
            if (test, init) in zero:
                z = zero[(test, init)]
                oc = z["output_check"]
                block["zero_shot"][init] = {"score": value(z), "sd_over_images": z["summary"][primary]["sd"], "threshold": z["threshold"],
                                            "threshold_at_end_of_grid": z["threshold_at_end_of_grid"], "ceiling": oc["ceiling"], "highest_output": oc["highest_output"],
                                            "share_at_highest": oc["mean_share_of_pixels_at_the_highest_output"],
                                            "beside": {b: value(z, key=b) for b in BESIDE[primary] if b in z["summary"]}}
                if oc["ceiling"]:
                    block["flags"].append(f"CEILING AT THE START: {init}, not trained further: highest output {oc['highest_output']:.6f} on {oc['mean_share_of_pixels_at_the_highest_output']:.3%} of the pixels")
        for k in plan["ks"][test]:
            cell: dict = {}
            for init in inits:
                recs = [few[(test, init, k, d)] for d in plan["draws"] if (test, init, k, d) in few]
                if not recs:
                    continue
                vals, wide = [value(r) for r in recs], [value(r, wide=True) for r in recs]
                ceilings = [r["output_check"]["ceiling"] for r in recs]
                empty = [int(r["output_check"].get("pictures_with_nothing_marked", 0)) for r in recs]
                cell[init] = {"draws": [r["draw"] for r in recs], "per_draw": vals, "per_draw_wide": wide, "ceilings": sum(ceilings), "empty": sum(e > 0 for e in empty)}
                block["scores"].append({
                    "init": init, "k": k, "n": len(recs), "complete": len(recs) == n_draws, "mean": mean(vals), "sd": sd(vals), "per_draw": vals, "draws": [r["draw"] for r in recs],
                    "wide_mean": mean(wide), "wide_sd": sd(wide), "per_draw_wide": wide, "thresholds": [r["threshold"] for r in recs],
                    "thresholds_wide": [r["wider_grid"]["threshold"] for r in recs], "at_end_of_grid": sum(bool(r["threshold_at_end_of_grid"]) for r in recs),
                    "at_end_of_wider_grid": sum(bool(r["wider_grid"]["threshold_at_end_of_grid"]) for r in recs),
                    "ceilings": sum(ceilings), "runs_with_a_picture_on_which_nothing_is_marked": sum(e > 0 for e in empty),
                    "highest_outputs": [r["output_check"]["highest_output"] for r in recs],
                    "share_at_highest": [r["output_check"]["mean_share_of_pixels_at_the_highest_output"] for r in recs],
                    "saturated": sum(bool(r["output_check"].get("saturated_at_one")) for r in recs),
                    "sd_over_images": mean([r["summary"][primary]["sd"] for r in recs]), "steps": recs[0]["steps"], "lr": recs[0]["lr"],
                    "train_time_s": mean([r["train_time_s"] for r in recs]),
                    "beside": {b: mean([value(r, key=b) for r in recs]) for b in BESIDE[primary] if b in recs[0]["summary"]},
                    "minus_zero_shot": None if init not in block["zero_shot"] else mean(vals) - block["zero_shot"][init]["score"],
                })
                for r in recs:
                    if r["output_check"]["ceiling"]:
                        oc = r["output_check"]
                        block["flags"].append(f"CEILING: {init}, k = {k}, draw {r['draw']}: highest output {oc['highest_output']:.6f} on "
                                              f"{max(oc['mean_share_of_pixels_at_the_highest_output'], oc.get('mean_share_of_pixels_at_each_pictures_own_highest', 0.0)):.3%} of the pixels")
                    if r["output_check"].get("pictures_with_nothing_marked", 0):
                        block["flags"].append(f"NOTHING MARKED: {init}, k = {k}, draw {r['draw']}: on {r['output_check']['pictures_with_nothing_marked']} of the {len(r['per_image'])} "
                                              f"validation pictures (threshold {r['threshold']})")

            def difference(a: str, b: str, kind: str) -> None:
                if a not in cell or b not in cell:
                    return
                both = [d for d in plan["draws"] if d in cell[a]["draws"] and d in cell[b]["draws"]]  # noqa: B023
                if not both:
                    return
                ds = [cell[a]["per_draw"][cell[a]["draws"].index(d)] - cell[b]["per_draw"][cell[b]["draws"].index(d)] for d in both]  # noqa: B023
                dw = [cell[a]["per_draw_wide"][cell[a]["draws"].index(d)] - cell[b]["per_draw_wide"][cell[b]["draws"].index(d)] for d in both]  # noqa: B023
                key = f"{test}|{a}|{b}"  # noqa: B023
                not_read = any(x in plan["pair_floors"] and plan["pair_floors"][x] is None for x in (key, f"{test}|{b}|{a}"))  # noqa: B023
                floor = None if not_read else fd_plan.floor_of(plan, test, a, b)  # noqa: B023
                reading, why = read_cell(ds, dw, floor, n_draws)
                block[kind].append({"a": a, "b": b, "k": k, "draws": both, "per_draw": ds, "mean": mean(ds), "sd": sd(ds), "per_draw_wide": dw,  # noqa: B023
                                    "wide_mean": mean(dw), "wide_sd": sd(dw), "floor": floor, "reading": reading, "why": why,
                                    "runs_with_a_ceiling": cell[a]["ceilings"] + cell[b]["ceilings"],  # noqa: B023
                                    "runs_that_mark_nothing_on_a_picture": cell[a]["empty"] + cell[b]["empty"]})  # noqa: B023

            for init in inits[1:]:
                difference(init, fd_plan.SCRATCH, "to_scratch")
            for a, b in fd_plan.pairs_of(plan, test):
                difference(a, b, "pairs")
        for kind in ("to_scratch", "pairs"):
            summary = {}
            for row in block[kind]:
                summary.setdefault((row["a"], row["b"]), []).append(row["reading"])
            block[kind + "_carried"] = [{"a": a, "b": b, "over_k": carried(v), "readings": v} for (a, b), v in summary.items()]
        block["use_of_labels"] = []
        for init in inits[1:]:
            rows = {r["k"]: r for r in block["to_scratch"] if r["a"] == init}
            if not rows:
                continue
            if not plan["well_above"].get(test):
                block["use_of_labels"].append({"init": init, "reading": "not read on this test: the from-scratch runs are not a sound yardstick here (addendum)"})
                continue
            at_most = max(plan["ks"][test])
            stays = at_most in rows and rows[at_most]["reading"] == "up"
            well = [k for k, r in rows.items() if r["reading"] == "up" and r["mean"] > plan["well_above"][test]]
            words = (f"the gain remains at k = {at_most}" if stays else "") + (" and " if stays and well else "") + (f"the gain is well above a point or two at k = {well}" if well else "")
            block["use_of_labels"].append({"init": init, "reading": ("speaks for better use of labels: " + words) if (stays or well) else
                                           "no more than a saving of training time can be read (no gain that remains at the largest k, none above "
                                           f"{plan['well_above'][test]:.3f})"})
        doc["tests"][test] = block
    doc["records_not_used"] = others
    return doc


def _f(x: float | None, signed: bool = False) -> str:
    if x is None:
        return "-"
    return f"{x:+.3f}" if signed else f"{x:.3f}"


def _draws(xs: list[float], signed: bool = False) -> str:
    return " / ".join(_f(x, signed) for x in xs)


def _name(init: str, plan: dict, test: str) -> str:
    if init in ROLE_WORDS:
        return ROLE_WORDS[init]
    return f"`{init}`" + (" ‡" if test in NOT_CLEAN else "")


def markdown(doc: dict, plan: dict) -> str:
    out = ["# The few-label test in its development form: tables", "",
           f"Written {doc['written_utc']} UTC by `code/fd_tables.py` from the records in `runs/` that carry the SHA-256 of the addendum "
           f"(`{doc['addendum_sha256']}`): {doc['jobs_with_a_record']} of {doc['jobs_planned']} jobs of the plan have a record"
           + (f"; {doc['versions_of_the_code_among_the_records']} VERSIONS OF THE CODE among them" if doc["versions_of_the_code_among_the_records"] > 1 else "") + ".", "",
           "Development form: k real labelled images of the real TRAINING part, scored on the real VALIDATION part alone. No test image was opened. "
           "A table per test; there is no number across tests. How a cell is read is fixed in `addendum.md` and computed here, not chosen: "
           "**up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and all of that holds "
           "with the wider threshold grid too; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in "
           f"{round(1 / plan['chance_of_a_cell']) if plan.get('chance_of_a_cell') else 5} cells when there is no difference at all (addendum), so a single cell is weak: read what is CARRIED over two or more k. "
           "A gain over scratch of a point or two at equal steps is partly a saving of training time (protocol, end of section 7).", ""]
    if doc["records_not_used"]:
        out += ["Records in `runs/` that are NOT used:", ""] + [f"- {x}" for x in doc["records_not_used"]] + [""]
    for test, block in doc["tests"].items():
        score = SCORE_NAMES[block["primary"]]
        ks = block["ks"]
        out += [f"## {TITLES.get(test, test)}", "",
                f"Scored on the {block['n_scored']} validation images ({block['scored_ids'][0]} to {block['scored_ids'][-1]}); {score}, mean over those images. "
                f"Three draws of the k training images ({', '.join('k = ' + str(k) for k in sorted(ks))}); the same draw and the same seed for every start. "
                "Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture."]
        if test in NOT_CLEAN:
            out += ["", NOT_CLEAN_TEXT]
        if block["flags"]:
            out += ["", "**Networks whose output has a ceiling, and runs that mark nothing on a validation picture** (a network with a ceiling has one operating point; its "
                    "score stands as measured, addendum rule 5; the cells of these runs are marked ^c and ^0):", ""] + [f"- {x}" for x in block["flags"]]
        by = {(r["init"], r["k"]): r for r in block["scores"]}
        out += ["", f"**1. {score} of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)", "",
                "| start | before any real label (its threshold) | " + " | ".join(f"k = {k}" for k in sorted(ks)) + " |", "|---|---|" + "---|" * len(ks)]
        for init in block["inits"]:
            z = block["zero_shot"].get(init)
            zs = "-" if init == fd_plan.SCRATCH else "not read yet" if z is None else (
                f"{_f(z['score'])} ({z['threshold']}{', END OF GRID' if z['threshold_at_end_of_grid'] else ''}{', CEILING' if z['ceiling'] else ''})")
            cells = []
            for k in sorted(ks):
                r = by.get((init, k))
                cells.append("not run" if r is None else f"{_f(r['mean'])} ± {_f(r['sd'])} ({_draws(r['per_draw'])})" + ("" if r["complete"] else f" [{r['n']} draws only]")
                             + (f" *{r['at_end_of_grid']}" if r["at_end_of_grid"] else "") + (f" ^c{r['ceilings']}" if r["ceilings"] else "")
                             + (f" ^0{r['runs_with_a_picture_on_which_nothing_is_marked']}" if r["runs_with_a_picture_on_which_nothing_is_marked"] else ""))
            out.append(f"| {_name(init, plan, test)} | {zs} | " + " | ".join(cells) + " |")

        def difference_table(kind: str, title: str) -> None:
            rows = block[kind]  # noqa: B023
            if not rows:
                return
            out.extend(["", title, "", "| a minus b | " + " | ".join(f"k = {k}: mean ± SD (draw 0 / 1 / 2) → reading" for k in sorted(ks)) + " | over k |",  # noqa: B023
                        "|---|" + "---|" * len(ks) + "---|"])  # noqa: B023
            over = {(c["a"], c["b"]): c["over_k"] for c in block[kind + "_carried"]}  # noqa: B023
            for a, b in dict.fromkeys((r["a"], r["b"]) for r in rows):
                cells = []
                for k in sorted(ks):  # noqa: B023
                    r = next((x for x in rows if (x["a"], x["b"], x["k"]) == (a, b, k)), None)
                    cells.append("not run" if r is None else f"{_f(r['mean'], True)} ± {_f(r['sd'])} ({_draws(r['per_draw'], True)}) → **{r['reading']}**" + (f" ({r['why']})" if r["why"] else "")
                                 + (f" ^c{r['runs_with_a_ceiling']}" if r["runs_with_a_ceiling"] else "") + (f" ^0{r['runs_that_mark_nothing_on_a_picture']}" if r["runs_that_mark_nothing_on_a_picture"] else ""))
                floors = {x["floor"] for x in rows if (x["a"], x["b"]) == (a, b)}
                other = "" if floors <= {plan["floors"][test]} else " [not read]" if floors == {None} else f" [floor {max(f for f in floors if f is not None):.3f}]"  # noqa: B023
                out.append(f"| {_name(a, plan, test)} minus {_name(b, plan, test)}{other} | " + " | ".join(cells) + f" | {over.get((a, b), '-')} |")  # noqa: B023

        difference_table("to_scratch", f"**2. Pre-trained minus from scratch, on the same draw** ({score}; floor {plan['floors'][test]:.3f})")
        if block["use_of_labels"]:
            out += ["", "Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):", ""]
            out += [f"- {_name(u['init'], plan, test)}: {u['reading']}" for u in block["use_of_labels"]]
        difference_table("pairs", f"**3. One pre-trained start minus another, on the same draw** ({score})")
        if block["scores"]:
            out += ["", f"**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; {score}; mean ± SD over the draws)", "",
                    "| | " + " | ".join(f"k = {k}" for k in sorted(ks)) + " |", "|---|" + "---|" * len(ks)]
            for init in block["inits"]:
                cells = []
                for k in sorted(ks):
                    r = by.get((init, k))
                    cells.append("not run" if r is None else f"{_f(r['wide_mean'])} ± {_f(r['wide_sd'])}" + (f" *{r['at_end_of_wider_grid']}" if r["at_end_of_wider_grid"] else ""))
                out.append(f"| {_name(init, plan, test)} | " + " | ".join(cells) + " |")
            for kind in ("to_scratch", "pairs"):
                for a, b in dict.fromkeys((r["a"], r["b"]) for r in block[kind]):
                    cells = []
                    for k in sorted(ks):
                        r = next((x for x in block[kind] if (x["a"], x["b"], x["k"]) == (a, b, k)), None)
                        cells.append("not run" if r is None else f"{_f(r['wide_mean'], True)} ± {_f(r['wide_sd'])} ({_draws(r['per_draw_wide'], True)})")
                    out.append(f"| {_name(a, plan, test)} minus {_name(b, plan, test)} | " + " | ".join(cells) + " |")
            names = [BESIDE_NAMES[b] for b in BESIDE[block["primary"]]]
            out += ["", "**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)", "",
                    "| start | k | thresholds (harness grid; wider grid) | " + " | ".join(names) + " | highest output per draw | share of pixels at it | after k labels minus before any |",
                    "|---|---|---|" + "---|" * len(names) + "---|---|---|"]
            for init in block["inits"]:
                z = block["zero_shot"].get(init)
                if z is not None:
                    out.append(f"| {_name(init, plan, test)} | 0 | {z['threshold']}{' END OF GRID' if z['threshold_at_end_of_grid'] else ''} | "
                               + " | ".join(_f(z["beside"].get(b)) for b in BESIDE[block["primary"]]) + f" | {z['highest_output']:.4f} | {z['share_at_highest']:.1e}{' CEILING' if z['ceiling'] else ''} | |")
                for k in sorted(ks):
                    r = by.get((init, k))
                    if r is None:
                        continue
                    out.append(f"| {_name(init, plan, test)} | {k} | {' / '.join(str(t) for t in r['thresholds'])}; {' / '.join(str(t) for t in r['thresholds_wide'])} | "
                               + " | ".join(_f(r["beside"].get(b)) for b in BESIDE[block["primary"]])
                               + f" | {' / '.join(f'{h:.4f}' for h in r['highest_outputs'])} | {' / '.join(f'{h:.1e}' for h in r['share_at_highest'])}"
                               + (f" CEILING in {r['ceilings']}" if r["ceilings"] else "") + f" | {_f(r['minus_zero_shot'], True)} |")
        out.append("")
    return "\n".join(out)


def write(doc: dict | None = None) -> dict:
    plan, _ = fd_plan.load()
    doc = build() if doc is None else doc
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    fd_paths.RESULTS_MD.write_text(markdown(doc, plan) + "\n")
    return doc


if __name__ == "__main__":
    try:
        d = write()
    except (FileNotFoundError, ValueError) as exc:
        print(f"NO TABLES: {exc}")
        sys.exit(2)
    print(f"{fd_machine.utc()} wrote {fd_paths.RESULTS_MD} and {fd_paths.RESULTS_JSON}: {d['jobs_with_a_record']} of {d['jobs_planned']} jobs have a record; "
          f"{len(d['records_not_used'])} records not used")
