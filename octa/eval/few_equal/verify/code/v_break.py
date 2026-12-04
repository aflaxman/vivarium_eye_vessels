"""Attempts to break the reading of the third few-label experiment, from the records and from my own tables. No PyTorch.

    python -I -B v_break.py   -> out/break.json, out/break.txt

A  the threshold (chosen on the k images; both grids; the marked share)
B  one validation image, one draw
C  what two trainings of a set lie apart, beside every difference that is read
D  the rate: where the two rates read differently, and the from-scratch arm at 0.0003
E  how thin the rule's decisions are (margins to the floor and to the spread)
F  the numbers of the answer's prose and of the summary that was handed on
G  the cells trained again by my own loop: the outputs at every threshold and without one
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402
import v_tables as vt  # noqa: E402  (my own tables)

lines: list[str] = []
doc: dict = {"written_utc": vc.utc()}


def say(s: str = "") -> None:
    lines.append(s)
    print(s)


def pts(x: float) -> str:
    return f"{100 * x:+.2f}"


def main() -> int:
    T = vt.build()
    E3 = vt.E3
    few = {n: r for n, r in E3.items() if r.get("stage") == "few_labels_equal"}
    octa = T["tests"]["octa500_3m"]
    say(f"# Attempts to break the reading, {vc.utc()} UTC")

    # ------------------------------------------------------------------------------------------------ A thresholds
    say("\n## A. The threshold")
    diff_grid = [n for n, r in few.items() if r["threshold"] != r["wider_grid"]["threshold"]]
    end_grid = [n for n, r in few.items() if r["threshold"] in (vc.GRID[0], vc.GRID[-1])]
    end_wide = [n for n, r in few.items() if r["wider_grid"]["threshold"] in (vc.WIDE[0], vc.WIDE[-1])]
    say(f"records whose threshold differs between the harness's grid and the wider grid: {len(diff_grid)} of {len(few)}; at an end of the harness's grid: {len(end_grid)}; at an end of the wider grid: {len(end_wide)}")
    doc["A"] = {"records_with_another_threshold_on_the_wider_grid": diff_grid, "at_an_end_of_the_grid": end_grid}
    n_cells, n_grid_differs = 0, []

    def walk_cells(fn) -> None:  # noqa: ANN001
        for test in vc.TESTS:
            for k, kd in T["tests"][test]["k"].items():
                for i, row in kd["vs_scratch"].items():
                    for v, c in row.items():
                        fn(test, k, f"{i} minus scratch, {v}", c)
                for i, c in kd["rate_effect"].items():
                    fn(test, k, f"{i}: 0.002 minus 0.0003", c)
                for p in kd["pairs"]:
                    for v in ("fast", "slow"):
                        for c in p["pairings"][v]:
                            fn(test, k, f"{c['a']} minus {c['b']}, {v}", c)
                for s, srow in kd["sets"].items():
                    for v, c in (srow.get("apart") or {}).items():
                        fn(test, k, f"{s}: training 1 minus training 2, {v}", c)

    def grid_fn(test, k, what, c) -> None:  # noqa: ANN001
        nonlocal n_cells
        if c.get("n") != 3:
            return
        n_cells += 1
        if c["harness_grid_alone"] != c["wider_grid_alone"]:
            n_grid_differs.append((test, k, what, c["harness_grid_alone"], c["wider_grid_alone"]))

    walk_cells(grid_fn)
    say(f"cells (every paired difference of my tables): {n_cells}; cells whose reading differs between the two grids: {len(n_grid_differs)} {n_grid_differs[:5]}")
    doc["A"]["cells"] = n_cells
    doc["A"]["cells_whose_reading_differs_between_the_grids"] = n_grid_differs
    thr_by = {}
    for test in vc.TESTS:
        for k, kd in T["tests"][test]["k"].items():
            for i, a in kd["arms"].items():
                for v in ("fast", "slow"):
                    if v in a and a[v]["n"] == 3:
                        thr_by[f"{test}|k{k}|{i}|{v}"] = {"thresholds": a[v]["thresholds"], "marked": a[v]["marked"], "fit": a[v]["fit"], "mean": a[v]["mean"], "end_loss": a[v]["end_loss"], "ceilings": a[v]["ceilings"]}
    label_share = {t: vc.mean([vc.mean([x["label_fraction"] for x in r["per_image"]]) for n, r in few.items() if r["test_set"] == t]) for t in vc.TESTS}
    say(f"labelled share of the validation images: {json.dumps({t: round(v, 4) for t, v in label_share.items()})}")
    say("thresholds from the k images, and the marked share on the validation part (OCTA-500; mean of three draws):")
    for k in ("1", "5", "20"):
        for v in ("fast", "slow"):
            row = []
            for i in ["scratch"] + list(vc.STARTS["octa500_3m"]):
                a = thr_by[f"octa500_3m|k{k}|{i}|{v}"]
                row.append(f"{i} {a['thresholds']} {a['marked']:.4f}")
            say(f"  k={k} {v}: " + "; ".join(row))
    # the score on the k training images tells the same story as the validation part? rank agreement arm by arm
    doc["A"]["thresholds"] = thr_by

    # ------------------------------------------------------------------------------------------- B one image, one draw
    say("\n## B. One validation image, one draw")
    rows_b = []
    for test in vc.TESTS:
        for k, kd in T["tests"][test]["k"].items():
            for i, row in kd["vs_scratch"].items():
                for v in ("fast", "slow"):
                    c = row[v]
                    if c.get("n") != 3:
                        continue
                    lod = c["without_one_draw"]
                    sgn = 1 if c["mean"] > 0 else -1
                    rows_b.append({"test": test, "k": k, "start": i, "rate": v, "mean": c["mean"], "sd": c["sd"], "per_draw": c["per_draw"], "reading": c["reading"], "mark": c["mark"],
                                   "without_one_image": c["without_one_image"], "without_one_draw": [min(lod), max(lod)], "image_draws": c["image_draws_with_the_sign_of_the_mean"],
                                   "smallest_draw": min(sgn * d for d in c["per_draw"]), "a_draw_under_the_floor": any(abs(d) < vc.FLOOR for d in c["per_draw"]),
                                   "under_the_floor_without_one_draw": min(sgn * x for x in lod) < vc.FLOOR})
    doc["B"] = rows_b
    ups = [r for r in rows_b if r["reading"] in ("up", "down")]
    say(f"cells 'a start minus scratch at the same rate' that read up or down: {len(ups)} of {len(rows_b)}")
    say("  of them: THIN (a mean without one image under the floor) " + str(sum(r["mark"] == "THIN" for r in ups))
        + "; with ONE DRAW under the floor " + str(sum(r["a_draw_under_the_floor"] for r in ups))
        + "; whose mean WITHOUT ONE DRAW falls under the floor " + str(sum(r["under_the_floor_without_one_draw"] for r in ups)))
    for r in ups:
        if r["mark"] or r["under_the_floor_without_one_draw"] or r["a_draw_under_the_floor"]:
            say(f"  {r['test']} k={r['k']} {r['start']} {r['rate']}: {r['mean']:+.4f}±{r['sd']:.4f} per draw {[round(x, 4) for x in r['per_draw']]} {r['reading']} {r['mark']}; "
                f"without one image {r['without_one_image'][0]:+.4f}..{r['without_one_image'][1]:+.4f}; without one draw {r['without_one_draw'][0]:+.4f}..{r['without_one_draw'][1]:+.4f}; "
                f"image-draws with the sign {r['image_draws'][0]} of {r['image_draws'][1]}")
    say("  image-draws on which the start is ahead of scratch, cells of the project's sets on OCTA-500:")
    for r in rows_b:
        if r["test"] == "octa500_3m" and r["start"].startswith("g1"):
            say(f"    k={r['k']:>2} {r['start']:24s} {r['rate']}: {r['image_draws'][0]} of {r['image_draws'][1]}  ({r['reading']})")

    # --------------------------------------------------------------------------------- C two trainings apart, beside gains
    say("\n## C. What two trainings of a set lie apart, beside what is read")
    rows_c = []
    for k, kd in octa["k"].items():
        for s, srow in kd["sets"].items():
            if "apart" not in srow:
                continue
            for v in ("fast", "slow"):
                ap = srow["apart"][v]
                rows_c.append({"k": k, "set": s, "rate": v, "gains": srow[v + "_means"], "apart": ap["mean"], "apart_per_draw": ap["per_draw"], "apart_sd": ap["sd"],
                               "apart_reading": ap["reading"], "apart_one_sign": min(ap["per_draw"]) > 0 or max(ap["per_draw"]) < 0, "set_reading": srow[v]})
    doc["C"] = {"sets": rows_c}
    aps = [abs(r["apart"]) for r in rows_c]
    say(f"two trainings of one set after the labels, |training 1 minus training 2|, mean of three draws: {100 * min(aps):.2f} to {100 * max(aps):.2f} points over {len(rows_c)} cells; "
        f"random curves {100 * min(abs(r['apart']) for r in rows_c if r['set'] == 'nullcurves'):.2f} to {100 * max(abs(r['apart']) for r in rows_c if r['set'] == 'nullcurves'):.2f}; "
        f"the three simulators {100 * min(abs(r['apart']) for r in rows_c if r['set'] != 'nullcurves'):.2f} to {100 * max(abs(r['apart']) for r in rows_c if r['set'] != 'nullcurves'):.2f}")
    say(f"  cells in which training 2 is ahead of training 1 in every draw: {sum(r['apart_one_sign'] and r['apart'] < 0 for r in rows_c)} of {len(rows_c)} "
        f"(training 1 ahead in every draw: {sum(r['apart_one_sign'] and r['apart'] > 0 for r in rows_c)})")
    for r in rows_c:
        say(f"  k={r['k']:>2} {r['set']:20s} {r['rate']}: gains {[pts(g) for g in r['gains']]} ({r['set_reading']}); apart {pts(r['apart'])} per draw {[pts(x) for x in r['apart_per_draw']]}")
    # pairs: the difference between two sets beside what the trainings of either lie apart
    rows_p = []
    for k, kd in octa["k"].items():
        ap = {(s, v): abs(srow["apart"][v]["mean"]) for s, srow in kd["sets"].items() if "apart" in srow for v in ("fast", "slow")}
        for p in kd["pairs"]:
            for v in ("fast", "slow"):
                ms = [c["mean"] for c in p["pairings"][v]]
                larger = max(ap.get((p["a"], v), 0.0), ap.get((p["b"], v), 0.0))
                n_up = sum(c["reading"] in ("up", "down") for c in p["pairings"][v])
                rows_p.append({"k": k, "pair": f"{p['a']} minus {p['b']}", "rate": v, "min": min(ms), "max": max(ms), "reading": p[v], "pairings_read": n_up, "pairings": len(ms),
                               "larger_apart_of_the_two_sets": larger, "smallest_difference_is_under_that": min(abs(m) for m in ms) < larger, "statement": p["statement"]})
    doc["C"]["pairs"] = rows_p
    say("  pairs of sets (one draw of each set): the range over the pairings of trainings, beside the larger 'apart' of the two sets at that rate and k")
    for r in rows_p:
        if r["pairings_read"] or r["reading"] != "nothing":
            say(f"  k={r['k']:>2} {r['pair']:44s} {r['rate']}: {pts(r['min'])}..{pts(r['max'])}  {r['pairings_read']} of {r['pairings']} pairings read -> {r['reading']}; "
                f"two trainings of one of the sets lie {100 * r['larger_apart_of_the_two_sets']:.2f} apart; statement at this k: {r['statement']}")
    read_pairs = [r for r in rows_p if r["reading"] in ("up", "down")]
    say(f"  pair readings up or down at a rate (all pairings agree): {len(read_pairs)}; of them with a pairing smaller than what two trainings of one of the sets lie apart: "
        f"{sum(r['smallest_difference_is_under_that'] for r in read_pairs)}")

    # ------------------------------------------------------------------------------------------------------ D the rate
    say("\n## D. The rate")
    for test in vc.TESTS:
        for k, kd in T["tests"][test]["k"].items():
            for s, srow in kd["sets"].items():
                if srow["fast"] != srow["slow"] and "incomplete" not in (srow["fast"], srow["slow"]):
                    say(f"  the two rates read differently: {test} k={k} {s}: 0.002 {srow['fast']} {[pts(m) for m in srow['fast_means']]}; 0.0003 {srow['slow']} {[pts(m) for m in srow['slow_means']]}; "
                        f"chosen on the k images {srow['chosen']} -> {srow['statement']}")
    say("  the from-scratch arm (OCTA-500): score, score on its own k images, end loss, ceilings, highest output per draw")
    scr = {}
    for k in vc.KS:
        for v in ("fast", "slow"):
            rs = [vt.rec3(v, "octa500_3m", k, d, "scratch") for d in vc.DRAWS]
            lb = [r["loss_by_twentieth"] for r in rs]
            scr[f"k{k}|{v}"] = {"score": [vc.rows_mean(r["per_image"]) for r in rs], "fit": [r["select_score"] for r in rs], "end_loss": [r["loss_last"] for r in rs],
                                "ceiling": [r["output_check"]["ceiling"] for r in rs], "highest_output": [r["output_check"]["highest_output"] for r in rs],
                                "thresholds": [r["threshold"] for r in rs], "marked": [vc.mean([x["pred_fraction"] for x in r["per_image"]]) for r in rs],
                                "loss_twentieth_17_to_20": [[round(x, 3) for x in c[16:]] for c in lb],
                                "loss_falls_over_the_last_fifth": [c[15] - c[19] for c in lb]}
            a = scr[f"k{k}|{v}"]
            say(f"    k={k:>2} {v}: Dice {[round(x, 4) for x in a['score']]} fit {[round(x, 4) for x in a['fit']]} end loss {[round(x, 3) for x in a['end_loss']]} ceiling {a['ceiling']} "
                f"highest output {[round(x, 4) for x in a['highest_output']]} thr {a['thresholds']} marked {[round(x, 4) for x in a['marked']]} last fifth of the loss falls by {[round(x, 3) for x in a['loss_falls_over_the_last_fifth']]}")
    doc["D"] = {"scratch": scr}
    # every arm at both rates: which is higher on validation, by draw
    higher = Counter()
    for k, kd in octa["k"].items():
        for i, c in kd["rate_effect"].items():
            for d in c["per_draw"]:
                higher["0.002 higher" if d > 0 else "0.0003 higher"] += 1
    say(f"  OCTA-500, arm-draws: {dict(higher)}")
    doc["D"]["octa_arm_draws"] = dict(higher)
    # what the higher rate gives a start beyond what it gives scratch (interaction), per training
    say("  what the higher rate gives a start beyond what it gives scratch (points; per training; OCTA-500):")
    for k, kd in octa["k"].items():
        sc = kd["rate_effect"]["scratch"]["per_draw"]
        row = []
        for i, c in kd["rate_effect"].items():
            if i == "scratch":
                continue
            inter = [a - b for a, b in zip(c["per_draw"], sc)]
            row.append(f"{i} {pts(vc.mean(inter))} ({'/'.join(pts(x) for x in inter)})")
        say(f"    k={k:>2}: scratch gains {pts(vc.mean(sc))}; " + "; ".join(row))

    # ----------------------------------------------------------------------------------- E how thin the rule's decisions are
    say("\n## E. How thin the decisions are")
    thin = []

    def thin_fn(test, k, what, c) -> None:  # noqa: ANN001
        if c.get("n") != 3:
            return
        m, s = abs(c["mean"]), c["sd"]
        one_sign = min(c["per_draw"]) > 0 or max(c["per_draw"]) < 0
        if c["reading"] in ("up", "down"):
            margin = min(m - vc.FLOOR, m - s)
            if margin < 0.002:
                thin.append((test, k, what, c["reading"], round(c["mean"], 4), round(s, 4), "decided by under 0.2 points (floor or spread)", c["mark"]))
        elif one_sign and m > s and vc.FLOOR - m < 0.002:
            thin.append((test, k, what, "nothing", round(c["mean"], 4), round(s, 4), "misses the floor by under 0.2 points", c["mark"]))
        elif one_sign and m >= vc.FLOOR and s - m < 0.002:
            thin.append((test, k, what, "nothing", round(c["mean"], 4), round(s, 4), "misses 'mean above spread' by under 0.2 points", c["mark"]))

    walk_cells(thin_fn)
    doc["E"] = thin
    say(f"cells decided by less than 0.2 points of Dice (at the floor or at the spread): {len(thin)} of {n_cells}")
    for t in thin:
        if "minus scratch" in t[2] or "0.002 minus 0.0003" in t[2]:
            say("  " + json.dumps(t))

    # --------------------------------------------------------------------------------------------- F numbers of the prose
    say("\n## F. Numbers of the prose")
    F: dict = {}
    z = octa["zero"]
    F["before any label"] = {s: round(v["score"], 4) for s, v in z.items()}
    # 89 of 90
    F["arm-draws on OCTA-500 in which 0.002 ended higher"] = [higher["0.002 higher"], sum(higher.values())]
    # 27 of 27 at k = 20 fast
    k20 = octa["k"]["20"]["vs_scratch"]
    F["k=20, 0.002: saved networks above scratch, draws"] = [sum(d > 0 for i in k20 for d in k20[i]["fast"]["per_draw"]), sum(len(k20[i]["fast"]["per_draw"]) for i in k20)]
    F["k=20, 0.002: means of the nine saved networks minus scratch, points"] = {i: round(100 * k20[i]["fast"]["mean"], 2) for i in k20}
    # lumen above picture label: 24 pairings
    lum = []
    for k, kd in octa["k"].items():
        p = next(p for p in kd["pairs"] if p["a"] == "g1lumen_units_inner" and p["b"] == "g1_units_inner")
        lum += [c["mean"] for v in ("fast", "slow") for c in p["pairings"][v]]
    F["lumen label minus picture label, 24 pairings: positive, min, max (points)"] = [sum(x > 0 for x in lum), len(lum), round(100 * min(lum), 2), round(100 * max(lum), 2)]
    # project sets against the earlier simulator: within a point? within half?
    for a in ("g1lumen_units_inner", "g1_units_inner"):
        ms = []
        for k, kd in octa["k"].items():
            p = next(p for p in kd["pairs"] if p["a"] == a and p["b"] == "kreitner")
            ms += [c["mean"] for v in ("fast", "slow") for c in p["pairings"][v]]
        F[f"{a} minus kreitner, 24 pairings: min, max (points); within a point; within half a point; negative"] = [round(100 * min(ms), 2), round(100 * max(ms), 2), sum(abs(x) < 0.01 for x in ms),
                                                                                                             sum(abs(x) < 0.005 for x in ms), sum(x < 0 for x in ms)]
    # random curves: share of the gain
    for k in ("1", "5", "20"):
        kd = octa["k"][k]
        for v in ("fast", "slow"):
            nul = vc.mean(kd["sets"]["nullcurves"][v + "_means"])
            lumen = vc.mean(kd["sets"]["g1lumen_units_inner"][v + "_means"])
            pic = vc.mean(kd["sets"]["g1_units_inner"][v + "_means"])
            kre = vc.mean(kd["sets"]["kreitner"][v + "_means"])
            p = next(p for p in kd["pairs"] if p["a"] == "g1lumen_units_inner" and p["b"] == "nullcurves")
            rng = [c["mean"] for c in p["pairings"][v]]
            F[f"k={k} {v}: means of two trainings minus scratch (points): random curves, earlier simulator, lumen label, picture label; lumen minus random curves over the pairings"] = [
                round(100 * nul, 2), round(100 * kre, 2), round(100 * lumen, 2), round(100 * pic, 2), round(100 * min(rng), 2), round(100 * max(rng), 2)]
    # one real label brings all nine saved networks within x points of each other at 0.002
    for k in ("1", "5", "20"):
        for v in ("fast", "slow"):
            ms = [octa["k"][k]["arms"][i][v]["mean"] for i in vc.STARTS["octa500_3m"]]
            F[f"k={k} {v}: the nine saved networks lie within (points)"] = round(100 * (max(ms) - min(ms)), 2)
    F["scratch on OCTA-500, mean Dice by k and rate"] = {f"k={k} {v}": round(octa["k"][k]["arms"]["scratch"][v]["mean"], 4) for k in ("1", "5", "20") for v in ("fast", "slow")}
    F["scratch on OCTA-500, end loss by k and rate"] = {f"k={k} {v}": round(octa["k"][k]["arms"]["scratch"][v]["end_loss"], 3) for k in ("1", "5", "20") for v in ("fast", "slow")}
    F["rate effect (0.002 minus 0.0003), points"] = {f"k={k}": {i: round(100 * c["mean"], 2) for i, c in octa["k"][k]["rate_effect"].items()} for k in ("1", "5", "20")}
    lead_before = [z["g1lumen_units_inner"]["score"] - z["g1_units_inner"]["score"], z["g1lumen_units_inner_t2"]["score"] - z["g1_units_inner_t2"]["score"],
                   z["g1lumen_units_inner"]["score"] - z["g1_units_inner_t2"]["score"], z["g1lumen_units_inner_t2"]["score"] - z["g1_units_inner"]["score"]]
    p1 = next(p for p in octa["k"]["1"]["pairs"] if p["a"] == "g1lumen_units_inner" and p["b"] == "g1_units_inner")
    after = [c["mean"] for c in p1["pairings"]["fast"]]
    F["lumen minus picture label before any label (points, four pairings) and after one label at 0.002; share gone"] = [
        [round(100 * x, 2) for x in lead_before], [round(100 * x, 2) for x in after], round(1 - vc.mean(after) / vc.mean(lead_before), 3)]
    # Giarratano k = 5
    g = T["tests"]["giarratano"]["k"]["5"]
    F["Giarratano k=5: start minus scratch at 0.0003 per draw (points)"] = {i: [round(100 * d, 2) for d in g["vs_scratch"][i]["slow"]["per_draw"]] for i in g["vs_scratch"]}
    F["Giarratano k=5: 0.002 minus 0.0003 per draw (points)"] = {i: [round(100 * d, 2) for d in c["per_draw"]] for i, c in g["rate_effect"].items()}
    F["Giarratano k=5: arms (mean Dice) at 0.002 / 0.0003"] = {i: [round(a["fast"]["mean"], 4), round(a["slow"]["mean"], 4)] for i, a in g["arms"].items()}
    F["Giarratano before any label"] = {s: round(v["score"], 4) for s, v in T["tests"]["giarratano"]["zero"].items()}
    F["Giarratano k=5 chosen counts [chose 0.002, chosen is the higher on validation] of 3"] = {i: [c["chose_0.002"], c["chosen_rate_is_the_higher_on_validation"]] for i, c in g["chosen_counts"].items()}
    # ROSE-1
    r5 = T["tests"]["rose1_svc"]["k"]["5"]
    F["ROSE-1 k=5: parts of the first test's unequal difference (points): unequal, start minus scratch both slow, scratch slow minus fast"] = {
        i: [round(100 * p["unequal"], 2), round(100 * p["start_minus_scratch_both_slow"], 2), round(100 * p["scratch_slow_minus_scratch_fast"], 2)] for i, p in r5["parts"].items()}
    gd = T["tests"]["rose1_svc"]["group_d"]
    for k in ("1", "20"):
        F[f"ROSE-1 k={k} (three experiments side by side): arms at 0.002 / 0.0003 with their sources"] = {
            i: [round(a["fast"]["mean"], 4), a["fast"]["source"], round(a["slow"]["mean"], 4), a["slow"]["source"]] for i, a in gd[k]["arms"].items() if "fast" in a and "slow" in a}
        F[f"ROSE-1 k={k}: start minus scratch at 0.002 / at 0.0003 / the first test's unequal (points)"] = {
            i: [round(100 * row["fast"]["mean"], 2) if "fast" in row else None, round(100 * row["slow"]["mean"], 2) if "slow" in row else None,
                round(100 * row["first_test_unequal"]["mean"], 2) if "first_test_unequal" in row else None] for i, row in gd[k]["vs_scratch"].items()}
        F[f"ROSE-1 k={k}: rate effect of scratch (points), reading, sources"] = [round(100 * gd[k]["rate_effect"]["scratch"]["mean"], 2), gd[k]["rate_effect"]["scratch"]["reading"],
                                                                                gd[k]["rate_effect"]["scratch"]["sources"]] if "scratch" in gd[k]["rate_effect"] else None
    doc["F"] = F
    for key, val in F.items():
        say(f"  {key}: {json.dumps(val)}")

    # ------------------------------------------------------------------------------------- G the cells trained again by my loop
    say("\n## G. Cells trained again by my own loop: the outputs at every threshold and without one (diagnostics; the best threshold uses validation labels and is no reading)")
    G = {}
    for p in sorted(vc.OUT.glob("retrain__own__*.json")):
        r = json.loads(p.read_text())
        c, d = r["cell"], r["diagnostics"]
        G[f"{c['test']}|k{c['k']}|d{c['draw']}|{c['variant']}|{c['init']}"] = {
            "identical_to_the_record": r["against_the_record"]["identical"], "dice": r["dice"], "threshold": r["threshold"], "best_threshold": d["best_threshold_on_validation_DIAGNOSTIC_ONLY"],
            "dice_at_best": d["dice_at_that_threshold"], "dice_at_0.5": d["dice_at_0.5"], "soft_dice": d["soft_dice"], "cross_entropy": d["cross_entropy"], "marked": d["marked_share"],
            "labelled": d["labelled_share"], "highest_output": d["highest_output"], "fit": r["select_score"], "by_threshold": d["validation_dice_by_threshold"]}
    doc["G"] = G
    for key, g_ in G.items():
        say(f"  {key}: identical {g_['identical_to_the_record']}; Dice {g_['dice']:.4f} at {g_['threshold']}; best {g_['dice_at_best']:.4f} at {g_['best_threshold']}; at 0.5 {g_['dice_at_0.5']:.4f}; "
            f"soft {g_['soft_dice']:.4f}; CE {g_['cross_entropy']:.4f}; marked {g_['marked']:.4f} (labelled {g_['labelled']:.4f}); highest output {g_['highest_output']:.4f}")
    groups: dict = {}
    for key in G:
        test, k, d, v, i = key.split("|")
        groups.setdefault((test, k, d, v), {})[i] = G[key]
    for (test, k, d, v), arms in sorted(groups.items()):
        if "scratch" in arms:
            for i, a in arms.items():
                if i == "scratch":
                    continue
                s = arms["scratch"]
                same_thr = {t: a["by_threshold"][t] - s["by_threshold"][t] for t in a["by_threshold"]}
                grid = [str(t) for t in vc.GRID]
                say(f"  {test} {k} {d} {v}: {i} minus scratch: at the thresholds the k images chose {pts(a['dice'] - s['dice'])}; at each arm's best threshold {pts(a['dice_at_best'] - s['dice_at_best'])}; "
                    f"both at 0.5 {pts(a['dice_at_0.5'] - s['dice_at_0.5'])}; at the same threshold, over the harness's grid {pts(min(same_thr[t] for t in grid))} to {pts(max(same_thr[t] for t in grid))}; "
                    f"soft Dice {pts(a['soft_dice'] - s['soft_dice'])}; cross-entropy {a['cross_entropy'] - s['cross_entropy']:+.4f}")
                doc.setdefault("G_differences", {})[f"{test}|{k}|{d}|{v}|{i} minus scratch"] = {
                    "at_the_chosen_thresholds": a["dice"] - s["dice"], "at_each_arms_best_threshold": a["dice_at_best"] - s["dice_at_best"], "both_at_0.5": a["dice_at_0.5"] - s["dice_at_0.5"],
                    "soft_dice": a["soft_dice"] - s["soft_dice"], "cross_entropy": a["cross_entropy"] - s["cross_entropy"],
                    "scratch_loses_to_its_own_best_threshold": s["dice_at_best"] - s["dice"], "start_loses_to_its_own_best_threshold": a["dice_at_best"] - a["dice"]}
    for (test, k, d), _ in sorted({(t, k, d): 0 for (t, k, d, v) in groups}.items()):
        for i in sorted({i for (t2, k2, d2, v2), arms in groups.items() if (t2, k2, d2) == (test, k, d) for i in arms}):
            f_, s_ = groups.get((test, k, d, "fast"), {}).get(i), groups.get((test, k, d, "slow"), {}).get(i)
            if f_ and s_:
                say(f"  {test} {k} {d} {i}: 0.002 minus 0.0003: at the chosen thresholds {pts(f_['dice'] - s_['dice'])}; at each run's best threshold {pts(f_['dice_at_best'] - s_['dice_at_best'])}; "
                    f"soft Dice {pts(f_['soft_dice'] - s_['soft_dice'])}")
    # ---- over the draws that I trained again: a pair of arms, mean of the draws (added 15:14 UTC)
    say("\n  over the draws trained again by my loop (a pair is listed with the draws for which BOTH arms were trained):")
    by_pair: dict = {}
    for (test, k, d, v), arms in sorted(groups.items()):
        if "scratch" not in arms:
            continue
        for i, a in arms.items():
            if i == "scratch":
                continue
            s = arms["scratch"]
            by_pair.setdefault((test, k, v, i), []).append({"draw": d, "chosen": a["dice"] - s["dice"], "best": a["dice_at_best"] - s["dice_at_best"], "at_0.5": a["dice_at_0.5"] - s["dice_at_0.5"],
                                                           "soft": a["soft_dice"] - s["soft_dice"], "scratch_loses_to_its_best_threshold": s["dice_at_best"] - s["dice"],
                                                           "start_loses_to_its_best_threshold": a["dice_at_best"] - a["dice"], "scratch_thr": [s["threshold"], s["best_threshold"]],
                                                           "start_thr": [a["threshold"], a["best_threshold"]], "scratch_marked": s["marked"], "start_marked": a["marked"]})
    doc["G_over_draws"] = {}
    for (test, k, v, i), rows in sorted(by_pair.items()):
        m = lambda key: vc.mean([r[key] for r in rows])  # noqa: E731
        doc["G_over_draws"][f"{test}|{k}|{v}|{i} minus scratch"] = {"draws": [r["draw"] for r in rows], "per_draw": rows, "mean_at_the_chosen_thresholds": m("chosen"),
                                                                    "mean_at_each_arms_best_threshold": m("best"), "mean_both_at_0.5": m("at_0.5")}
        say(f"    {test} {k} {v}: {i} minus scratch, draws {[r['draw'] for r in rows]}: at the chosen thresholds {pts(m('chosen'))} ({'/'.join(pts(r['chosen']) for r in rows)}); "
            f"at each arm's best threshold {pts(m('best'))} ({'/'.join(pts(r['best']) for r in rows)}); both at 0.5 {pts(m('at_0.5'))}; "
            f"scratch loses {'/'.join(pts(r['scratch_loses_to_its_best_threshold']) for r in rows)} to its best threshold (chosen, best: {[r['scratch_thr'] for r in rows]}), "
            f"the start {'/'.join(pts(r['start_loses_to_its_best_threshold']) for r in rows)} ({[r['start_thr'] for r in rows]})")
    scr: dict = {}
    for (test, k, d, v), arms in sorted(groups.items()):
        if "scratch" in arms:
            scr.setdefault((test, k, d), {})[v] = arms["scratch"]
    rows = [(key, a) for key, a in sorted(scr.items()) if "fast" in a and "slow" in a]
    for (test, k, d), a in rows:
        say(f"    {test} {k} {d}: from scratch, 0.002 minus 0.0003: at the chosen thresholds {pts(a['fast']['dice'] - a['slow']['dice'])}; at each run's best threshold {pts(a['fast']['dice_at_best'] - a['slow']['dice_at_best'])}; "
            f"the slow run loses {pts(a['slow']['dice_at_best'] - a['slow']['dice'])} to its best threshold, the fast run {pts(a['fast']['dice_at_best'] - a['fast']['dice'])}")
    doc["G_scratch_rate"] = {f"{t}|{k}|{d}": {"chosen": a["fast"]["dice"] - a["slow"]["dice"], "best": a["fast"]["dice_at_best"] - a["slow"]["dice_at_best"]} for (t, k, d), a in rows}
    (vc.OUT / "break.json").write_text(json.dumps(doc, indent=1))
    (vc.OUT / "break.txt").write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
