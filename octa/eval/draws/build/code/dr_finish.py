"""Builds ../answer.md at the end of the stage. By the second builder. No PyTorch.

    python -I -B dr_finish.py            writes ../answer.md and ../answer_facts.json
    python -I -B dr_finish.py --show     prints the answer and writes nothing

The first builder's answer maker (dr_answer.py) fills the places TABLES, READING, RUN, SHA and CHECK of ../answer_src.md
by code from ../results.json; its functions are used here unchanged, so the tables and the section called the reading
are the first builder's code and the sentences that the addendum (section 5) fixed for each outcome. This file fills the
places that the first builder left for the end and could not write before it was cut (END, SHORT, MADE_AGAIN,
DESCRIPTION, CHANGED, OWNER) and three that the second builder added (RECOUNT, NOT_RUN, READING_MORE: sentences of the
addendum's section 5 that the first builder's reading() leaves out, in the addendum's words). Their sentences are
mine and were written after numbers of this experiment were seen: that is said in the answer, and the description is
marked as a description. Every NUMBER in them is taken from results.json here, none is typed, and every comparing word
(larger, smaller, the same word, in n of m cells) is computed from those numbers, so that a sentence cannot say what the
tables do not. It refuses to write while a place is unfilled, while the three computations differ, or while the tables
are older than the last record.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import dr_answer  # noqa: E402  the first builder's: tables(), reading(), run_facts()

TEST = "octa500_3m"
KS = (1, 5, 20)
RATES = (("fast", 0.002), ("slow", 0.0003))
DIFFER, NOTHING = "the draws differ", "no difference that can be read"


def f(x: float) -> str:
    return f"{x:+.4f}"


def a(x: float) -> str:
    return f"{abs(x):.4f}"


def fl(xs: list[float]) -> str:
    return ", ".join(f(x) for x in xs)


def labels(k: int) -> str:
    return "one label" if k == 1 else f"{k} labels"


def listing(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def times(x: float) -> str:
    return f"{x:.0f}" if x >= 10 else f"{x:.1f}"


def pt(x: float) -> str:
    """A difference of Dice in points (a point is 0.01), two decimals, without a sign."""
    return f"{abs(x) * 100:.2f}"


NAMES = ("`g1lumen_units_inner` is the project's set with the lumen label (the recipe of U, of the null set and of the earlier set of this experiment; the first test's start is `earlier_s0`), "
         "`g1_units_inner` the project's set with the picture label, `kreitner` the earlier simulator, `nullcurves` random curves")


def cells_of(doc: dict) -> dict:
    return {(k, lr): doc["cells"][f"{v}|{k}"] for k in KS for v, lr in RATES}


def read_cells(doc: dict) -> dict:
    return {key: c for key, c in cells_of(doc).items() if c.get("reading")}


def first_tests_pairs(plan: dict) -> dict:
    """The differences between two KINDS of starts of the first test (not against scratch), per k, with rules 2 and 3 of the first addendum applied to their per-draw values."""
    out = {}
    for k in KS:
        rows = []
        for name, x in plan["known_before"]["first_test_octa500_3m"][str(k)]["pairs"].items():
            if "scratch" in name:
                continue
            d = x["per_draw"]
            one_sign = min(d) > 0 or max(d) < 0
            rows.append({"pair": name, "mean": x["mean"], "sd": x["sd"], "read": bool(one_sign and abs(x["mean"]) > x["sd"] and abs(x["mean"]) >= plan["floors"][TEST])})
        out[k] = rows
    return out


def facts_of(doc: dict, plan: dict) -> dict:
    """What the sentences below rest on, computed once; written to answer_facts.json beside the answer."""
    rc = read_cells(doc)
    z = doc["zero_label"]
    out: dict = {"cells_read": len(rc), "cells_planned": 6, "floor": doc["floor"]}
    out["after_k"] = {str(k): doc["after_k"][str(k)]["word"] for k in KS}
    out["words"] = {f"{k}|{lr}": c["reading"]["word"] for (k, lr), c in rc.items()}
    out["all_nothing"] = bool(rc) and len(rc) == 6 and all(w == NOTHING for w in out["words"].values())
    out["any_differ"] = any(w == DIFFER for w in out["words"].values())
    out["marks"] = {f"{k}|{lr}": c["reading"]["marks"] for (k, lr), c in rc.items() if c["reading"]["marks"]}
    out["D"] = {f"{k}|{lr}": c["reading"]["mean"] for (k, lr), c in rc.items()}
    out["W"] = {f"{k}|{lr}": c["reading"]["W"] for (k, lr), c in rc.items()}
    out["largest_abs_D"] = max((abs(x) for x in out["D"].values()), default=None)
    out["smallest_W"] = min(out["W"].values(), default=None)
    out["largest_W"] = max(out["W"].values(), default=None)
    out["D_smaller_than_W_in"] = sum(abs(out["D"][key]) < out["W"][key] for key in out["D"])
    out["W_over_D"] = {key: (out["W"][key] / abs(out["D"][key]) if out["D"][key] else None) for key in out["D"]}
    out["trainings_each"] = {f"{k}|{lr}": c["reading"]["trainings_each"] for (k, lr), c in rc.items()}
    out["one_sign_over_the_draws_in"] = sum((min(c["reading"]["per_draw"]) > 0 or max(c["reading"]["per_draw"]) < 0) for c in rc.values())
    loo = [x for c in rc.values() for x in c["reading"]["without_one_image"]]
    out["largest_abs_D_without_one_image"] = max((abs(x) for x in loo), default=None)
    singles = {f"{k}|{lr}": [x["mean"] for x in c["reading"]["singles"].values()] for (k, lr), c in rc.items()}
    out["singles_range"] = {key: [min(v), max(v)] for key, v in singles.items()}
    out["largest_abs_single"] = max((abs(x) for v in singles.values() for x in v), default=None)
    out["singles_of_both_signs_in"] = sum(min(v) < 0 < max(v) for v in singles.values())
    if z:
        out["D_0"], out["W_0"] = z["null_minus_U"]["mean"], z["W_0"]
        out["share_left"] = {f"{k}|{lr}": c["share_of_the_difference_with_no_label"] for (k, lr), c in rc.items()}
    # the seed of the pre-training: the same pair of seeds in U and in the null set
    seed_rows = []
    for (k, lr), c in rc.items():
        w = {x["pair"]: x["mean"] for x in c["reading"]["within"]}
        for i, j in ((0, 1), (0, 2), (1, 2)):
            pu, pn = f"U_s{i} minus U_s{j}", f"null_s{i} minus null_s{j}"
            if pu in w and pn in w:
                seed_rows.append({"k": k, "rate": lr, "seeds": f"s{i} minus s{j}", "U": w[pu], "null": w[pn]})
    out["seed_pairs"] = seed_rows
    out["seed_pairs_same_sign_in_both_sets"] = sum((r["U"] > 0) == (r["null"] > 0) for r in seed_rows)
    out["s0_below_s1_in"] = sum(r["U"] < 0 for r in seed_rows if r["seeds"] == "s0 minus s1") + sum(r["null"] < 0 for r in seed_rows if r["seeds"] == "s0 minus s1")
    out["s0_s1_values"] = 2 * sum(r["seeds"] == "s0 minus s1" for r in seed_rows)
    if len(seed_rows) > 2:
        xs, ys = [r["U"] for r in seed_rows], [r["null"] for r in seed_rows]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx, syy = sum((x - mx) ** 2 for x in xs), sum((y - my) ** 2 for y in ys)
        out["seed_pairs_correlation"] = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sxx * syy) ** 0.5) if sxx > 0 and syy > 0 else None
    lowest = []
    for (k, lr), c in rc.items():
        for sname in ("U", "null"):
            w = {x["pair"]: x["mean"] for x in c["reading"]["within"] if x["set"] == sname}
            lowest.append(all(v < 0 for pair, v in w.items() if pair.startswith(f"{sname}_s0 minus")))
    out["seed_0_is_the_lowest_of_its_set_in"], out["seed_0_cases"] = sum(lowest), len(lowest)
    sbs = [x["mean"] for c in rc.values() for x in c["seed_by_seed"]["pairs"].values()]
    out["seed_by_seed_range"] = [min(sbs), max(sbs)] if sbs else None
    # against scratch
    out["against_scratch"] = {}
    for (k, lr), c in rc.items():
        sa = c.get("set_against_scratch")
        if sa:
            out["against_scratch"][f"{k}|{lr}"] = {s: {"gain": x["gain"], "reading": x["reading"], "readings": x["readings"]} for s, x in sa.items()}
    out["hangs_on_the_draw_at"] = [f"k = {k}, {lr}" for (k, lr), c in rc.items() if c.get("reading_against_scratch_hangs_on_the_draw")]
    out["cells_read_against_scratch"] = sum("reading_against_scratch_hangs_on_the_draw" in c for c in rc.values())
    # the earlier set
    out["earlier"] = {f"{k}|{lr}": {"minus_U": c["earlier"]["minus_U"]["mean"], "minus_null": c["earlier"]["minus_null"]["mean"], "within": c["earlier"]["within"][0]["mean"],
                                    "minus_U_per_draw": c["earlier"]["minus_U"]["per_draw"], "minus_null_per_draw": c["earlier"]["minus_null"]["per_draw"]}
                      for (k, lr), c in rc.items() if c.get("earlier")}
    out["welch"] = {f"{k}|{lr}": c["welch"] for (k, lr), c in rc.items() if c.get("welch")}
    out["rough_count"] = {f"{k}|{lr}": c["rough_count_of_draws_for_the_floor"] for (k, lr), c in rc.items()}
    out["first_tests_pairs"] = {str(k): v for k, v in first_tests_pairs(plan).items()}
    out["smallest_read_difference_of_the_first_test"] = {str(k): min((abs(r["mean"]) for r in v if r["read"]), default=None) for k, v in first_tests_pairs(plan).items()}
    out["blocks"] = doc["blocks"]
    out["blocks_not_run"] = [name.split(":")[0] for name, b in doc["blocks"].items() if b["with_a_record"] == 0]
    out["blocks_incomplete"] = [name.split(":")[0] for name, b in doc["blocks"].items() if 0 < b["with_a_record"] < b["planned"]]
    return out


def short(doc: dict, plan: dict, fa: dict, run: dict) -> str:
    rc = read_cells(doc)
    z = doc["zero_label"]
    L: list[str] = []
    cut = fa["blocks_not_run"] or fa["blocks_incomplete"]
    L.append(f"- **What was run.** {doc['trainings_with_a_record']} of {doc['trainings_planned']} trainings"
             + (" (every block of the plan; nothing was cut)" if not cut else f" (not run: {', '.join(fa['blocks_not_run']) or 'none'}; incomplete: {', '.join(fa['blocks_incomplete']) or 'none'}; see section 3)")
             + f", {run['spent_min']:.0f} of the 150 minutes of the budget: training from scratch, three networks pre-trained on the set U, three on the null set (the same eyes and trees, the capillaries and the noise drawn again), "
             "two on the earlier set of other eyes, each trained further on 1, 5 and 20 labelled images of OCTA-500 at 0.002 and at 0.0003, on three draws of the labelled images; scored on the ten validation eyes.")
    L.append("- **By the rule that was fixed beforehand:** " + "; ".join(f"k = {k}: **{doc['after_k'][str(k)]['word']}**" for k in KS) + ".")
    if z and rc:
        parts = []
        for k in KS:
            sub = [f"{f(rc[(k, lr)]['reading']['mean'])} at {lr} (W = {rc[(k, lr)]['reading']['W']:.4f})" for _, lr in RATES if (k, lr) in rc]
            if sub:
                parts.append(f"with {labels(k)} " + " and ".join(sub))
        L.append(f"- **The numbers.** Null minus U, in Dice: with no label {f(z['null_minus_U']['mean'])} (two trainings of one draw lie at most {z['W_0']:.4f} apart); " + "; ".join(parts)
                 + f". The floor of the few-label tables is 0.010. In {fa['D_smaller_than_W_in']} of the {fa['cells_read']} cells that were read the two draws lie nearer to each other than two trainings of ONE draw do"
                 + (f"; the largest |D| after labels is {fa['largest_abs_D']:.4f}, and {fa['largest_abs_D_without_one_image']:.4f} when one validation image is left out." if fa["largest_abs_D"] is not None else "."))
    if fa["all_nothing"]:
        L.append("- **What follows by the rule** (addendum, section 5), at each of the three k: this pair of draws gives no reason against reading, from one draw each, a difference between two simulated starts that passes the "
                 "first test's rule (one sign, mean above spread, 0.010 or more); a difference under the floor stays unread, as before; and it does not say that draws do not differ after labels. "
                 "A later comparison keeps at least one null pair beside it.")
    else:
        L.append("- **What follows by the rule** (addendum, section 5) is said for each k in section 5 below: where the draws differ after k labels, simulated starts cannot be ranked from one draw each at that k; "
                 "where no difference can be read, the pair gives no reason against reading a difference of 0.010 or more from one draw each; where it depends on the rate, each rate has its own sentence.")
    if fa["cells_read_against_scratch"]:
        L.append("- **Start minus training from scratch**, by the first test's rule at equal rates: "
                 + ("the set U and the null set get the same word at every k and rate; in this pair that kind of reading did not hang on the draw." if not fa["hangs_on_the_draw_at"] else
                    f"the set U and the null set get two different words at {'; '.join(fa['hangs_on_the_draw_at'])}: there that kind of reading hangs on the draw of the start."))
    L.append("- **What it cannot say**: one pair of draws (no scatter between draws), three draws of the labelled images, ten validation images, one small network, one test, and a null set that re-draws more than the capillaries "
             "(section 7). It was designed after the tree experiment, its check and the first few-label test were seen (section 2).")
    L.append("- **Who.** Two builders, both AI models: the first fixed the rules, wrote the code and started the queue, and was cut when the worker of the session was restarted (about 13:54 UTC); "
             "the second waited for the queue, computed the tables a third time and wrote the sentences of this answer. Nothing of the rules, of the code that runs a training or of the queue was changed after the rules were fixed "
             "at 11:45 UTC, and the table maker was written before the first score (section 8).")
    return "\n".join(L)


def made_again(doc: dict) -> str:
    ma = doc["first_test_cells_made_again"]
    if not ma:
        return "No cell of the first test has a record here."
    same = sum(x["same"] for x in ma)
    text = (f"Cells of the first test made again (addendum 4.8): {same} of the {len(ma)} runs that are also cells of the first test (training from scratch at 0.002; `earlier_s0`, the first test's `g1lumen_units_inner`, at 0.0003) "
            "are the first test's records again in threshold, score on the trained images, first and last loss, the scores of every validation image on both grids, steps, rate, seed and images.")
    if same < len(ma):
        text += (" THIS COPY OF THE CODE DOES NOT GIVE THE FIRST TEST'S NUMBERS in: "
                 + "; ".join(f"{x['cell']} ({', '.join(x['fields_that_differ'])}; Dice {x['dice_mine']:.6f} here, {x['dice_first_test']:.6f} there)" for x in ma if not x["same"]) + ".")
    return text


def share_of_the_gain(fa: dict) -> str:
    """|D| as a share of the mean gain of the two draws over scratch, cell by cell; the cells with a gain of two points or more apart from the others."""
    rows = []
    for key, x in fa["against_scratch"].items():
        if "U" in x and "null" in x:
            g = (x["U"]["gain"] + x["null"]["gain"]) / 2.0
            k, lr = key.split("|")
            rows.append({"cell": f"k = {k}, {lr}", "gain": g, "share": abs(fa["D"][key]) / abs(g)})
    if not rows:
        return ""
    large, small = [r for r in rows if r["gain"] >= 0.020], [r for r in rows if r["gain"] < 0.020]
    text = "As a share of the mean gain of the two draws |D| is " + listing([f"{r['cell']}: {100.0 * r['share']:.0f} %" for r in rows]) + ". "
    if large:
        text += f"Where the gain is two points or more ({len(large)} cells) the draw moves at most {100.0 * max(r['share'] for r in large):.0f} % of it. "
    if small:
        text += (f"Where the gain is smaller ({listing([r['cell'] for r in small])}; {min(r['gain'] for r in small):+.4f} to {max(r['gain'] for r in small):+.4f}) |D| is up to {100.0 * max(r['share'] for r in small):.0f} % of it, "
                 "and a small D says less there: less of the pre-training is left in the score to differ by. ")
    return text


def unread_against_w(ft: dict, rc: dict, fa: dict) -> str:
    """The differences between two kinds of starts that the first test does NOT read, held against W of the same k at 0.0003."""
    rows = [(k, r) for k in KS if (k, 0.0003) in rc for r in ft[k] if not r["read"]]
    if not rows:
        return "The first test leaves no difference between two kinds of starts unread at these k."
    inside = [(k, r) for k, r in rows if abs(r["mean"]) <= rc[(k, 0.0003)]["reading"]["W"]]
    outside = [(k, r) for k, r in rows if (k, r) not in inside]
    text = (f"Of the {len(rows)} differences between two kinds of starts that the first test leaves unread, {len(inside)} "
            + ("is" if len(inside) == 1 else "are") + " no larger than W of the same k at 0.0003, that is than what two trainings of ONE set lie apart here"
            + (" (" + "; ".join(f"k = {k}: {r['pair']} {r['mean']:+.4f}, W {rc[(k, 0.0003)]['reading']['W']:.4f}" for k, r in inside) + ")" if inside else "")
            + (": for those this experiment adds a second reason to leave them unread. " if inside else ". "))
    if outside:
        text += (f"The other {len(outside)} lie between W and the floor (" + "; ".join(f"k = {k}: {r['pair']} {r['mean']:+.4f}" for k, r in outside)
                 + "): larger than two trainings of one set lie apart here, and larger than this re-draw moved a score, but under the floor, where the rule reads nothing.")
    return text


def description(doc: dict, plan: dict, fa: dict) -> str:
    rc = read_cells(doc)
    z = doc["zero_label"]
    L: list[str] = []
    add = L.append
    add("Everything in this section is a description. Points marked **(fixed)** are descriptions that the addendum said beforehand would be given (4.5 to 4.7 and section 5); points marked **(after the numbers)** "
        "were chosen by me after the numbers of this experiment were seen, and weigh less for that. None of them makes or unmakes a word of section 5.")
    add("")
    n = 0
    if z and rc:
        n += 1
        shares = "; ".join(f"k = {k}: " + " and ".join(f"{c['share_of_the_difference_with_no_label']:+.2f} at {lr}" for (kk, lr), c in rc.items() if kk == k) for k in KS if any(kk == k for kk, _ in rc))
        ratios = [x for x in fa["W_over_D"].values() if x is not None]
        add(f"{n}. **(fixed) The share of the difference with no label that is left.** With no label the null set lies {f(fa['D_0'])} above U, which is more than two trainings of one draw lie apart there ({fa['W_0']:.4f}) "
            f"and under the floor. After labels the share of it that is left is: {shares}. "
            + (f"In all {fa['cells_read']} cells |D| is smaller than W: after labels the two draws lie nearer to each other than two trainings of one draw do (W is {times(min(ratios))} to {times(max(ratios))} times |D|). "
               if fa["D_smaller_than_W_in"] == fa["cells_read"] else
               f"|D| is smaller than W in {fa['D_smaller_than_W_in']} of {fa['cells_read']} cells. ")
            + f"The three draws of the labelled images give D one sign in {fa['one_sign_over_the_draws_in']} of {fa['cells_read']} cells. "
            "Part of the difference with no label was the threshold, which each network took from the nine simulated threshold pictures of its own set (0.10 to 0.15 for U, 0.20 to 0.25 for the null set; addendum 2.3); "
            "after labels every run takes its threshold from its k real images, by one rule for every arm.")
    two = {(k, lr): c["with_s0_and_s1_alone"] for (k, lr), c in rc.items() if c.get("with_s0_and_s1_alone")}
    if two:
        n += 1
        other = [(k, lr) for (k, lr), t in two.items() if t["word"] != rc[(k, lr)]["reading"]["word"]]
        add(f"{n}. **(fixed) The same with the trainings s0 and s1 alone** (addendum 4.4: where three trainings of each set count, the numbers of two stand beside the reading; they are what the queue had after its first three blocks). "
            + "; ".join(f"k = {k}, {lr}: D {f(t['mean'])} ({fl(t['per_draw'])}), W {t['W']:.4f}, {t['word']}" for (k, lr), t in two.items()) + ". "
            + ("The word is the same with two trainings and with three in every cell. " if not other else
               "THE WORD WITH TWO TRAININGS IS ANOTHER THAN WITH THREE at " + "; ".join(f"k = {k}, {lr}" for k, lr in other) + ". ")
            + f"The third training moves D by {min(abs(t['mean'] - rc[key]['reading']['mean']) for key, t in two.items()):.4f} to {max(abs(t['mean'] - rc[key]['reading']['mean']) for key, t in two.items()):.4f}.")
    if rc:
        n += 1
        ft = first_tests_pairs(plan)
        per_k = []
        reaches = []
        for k in KS:
            if (k, 0.0003) not in rc:
                continue
            read = [r for r in ft[k] if r["read"]]
            unread = [r for r in ft[k] if not r["read"]]
            d = abs(rc[(k, 0.0003)]["reading"]["mean"])
            smallest = min(read, key=lambda r: abs(r["mean"])) if read else None
            if smallest is not None and d >= abs(smallest["mean"]):
                reaches.append(k)
            per_k.append(f"k = {k}: |D| = {d:.4f}; the first test reads " + (listing([f"{r['pair']} {r['mean']:+.4f}" for r in read]) if read else "no pair of two kinds of starts")
                         + (f"; it does not read {listing([f'''{r['pair']} {r['mean']:+.4f}''' for r in unread])}" if unread else ""))
        add(f"{n}. **(fixed) Beside the differences between kinds of starts that the few-label tables read** (the first test, every start trained further at 0.0003; the words by rules 2 and 3 of the first addendum from the "
            "per-draw values in the plan block, and they are the words of the first test's own tables; " + NAMES + "). " + ". ".join(per_k) + ". "
            + ("At no k is |D| as large as a difference that the first test reads between two kinds of starts"
               + (f": the smallest of those is {min(abs(r['mean']) for k in KS for r in ft[k] if r['read']):.4f}, the largest |D| at 0.0003 is {max(abs(c['reading']['mean']) for (k, lr), c in rc.items() if lr == 0.0003):.4f}. " if any(lr == 0.0003 for _, lr in rc) else ". ")
               if not reaches else f"AT k = {', '.join(str(k) for k in reaches)} |D| IS AS LARGE AS A DIFFERENCE THAT THE FIRST TEST READS between two kinds of starts. ")
            + unread_against_w(ft, rc, fa) + " For the rate of 0.002 no checked experiment gives a difference between kinds of starts on OCTA-500.")
    if fa["seed_pairs"]:
        n += 1
        rows = fa["seed_pairs"]
        kinds = [x for x in ("s0 minus s1", "s0 minus s2", "s1 minus s2") if any(r["seeds"] == x for r in rows)]
        per_kind = []
        for kind in kinds:
            rs = [r for r in rows if r["seeds"] == kind]
            per_kind.append(f"{kind}: U {fl([r['U'] for r in rs])}; null {fl([r['null'] for r in rs])} (the same sign in both sets in {sum((r['U'] > 0) == (r['null'] > 0) for r in rs)} of {len(rs)} cells)")
        corr = fa.get("seed_pairs_correlation") if len(kinds) > 1 else None
        alike = fa["seed_pairs_same_sign_in_both_sets"] >= 0.75 * len(rows)
        add(f"{n}. **(after the numbers; 'seed by seed' was fixed) The seed of the pre-training and the draw.** The trainings `s`i of U and `s`i of the null set share their first weights and the order of their pictures and windows "
            "(addendum 2.3). What two trainings of one set lie apart after labels, in the order of the cells of table 3 (k = 1, 5, 20; at each 0.002, then 0.0003): " + ". ".join(per_kind) + ". "
            f"The difference between two seeds has the same sign in U and in the null set in {fa['seed_pairs_same_sign_in_both_sets']} of {len(rows)} pairs of seeds over the cells"
            + (f" (correlation between the two sets' values {corr:+.2f})" if corr is not None else "") + ". "
            + (f"With no label the trainings s0 and s1 are level in both sets ({f(z['within']['U_s0 minus U_s1'])} in U, {f(z['within']['null_s0 minus null_s1'])} in the null set). " if z else "")
            + f"Seed by seed (null `s`i minus U `s`i: the draw with the seed held) the differences lie between {f(fa['seed_by_seed_range'][0])} and {f(fa['seed_by_seed_range'][1])}. "
            + ("So what two trainings of one draw lie apart after labels is for the most part an offset that belongs to the seed of the pre-training and shows in both draws alike; it is not scatter that is "
               "independent from one training to the next, and it is larger than what the draw moves." if alike and (corr is None or corr > 0.5) and fa["D_smaller_than_W_in"] == fa["cells_read"] else
               f"The training of seed 0 is the lowest of its set in {fa['seed_0_is_the_lowest_of_its_set_in']} of {fa['seed_0_cases']} cases (cells times sets), in U and in the null set alike; "
               "the other seeds do not keep their order from one set to the other. So part of what two trainings of one draw lie apart after labels goes with the seed of the pre-training in both draws, and part is scatter "
               "that the two draws do not share." if fa["seed_0_is_the_lowest_of_its_set_in"] >= 0.9 * fa["seed_0_cases"] else
               "The seeds do not order the two sets alike throughout: part of what two trainings of one draw lie apart is scatter that the two draws do not share."))
    if rc:
        n += 1
        add(f"{n}. **(fixed: every single value; the sentence is after the numbers) One training of each draw.** The starts of the first test had one training each. Had each of these two draws had one, the difference "
            "'null minus U' would have been, depending on which trainings were taken (table 2): "
            + "; ".join(f"k = {k}, {lr}: {f(fa['singles_range'][f'{k}|{lr}'][0])} to {f(fa['singles_range'][f'{k}|{lr}'][1])}" for (k, lr) in rc)
            + f". The largest of them is {fa['largest_abs_single']:.4f}"
            + (", under the floor of 0.010" if fa["largest_abs_single"] < fa["floor"] else ", AT OR ABOVE THE FLOOR of 0.010")
            + f"; in {fa['singles_of_both_signs_in']} of {fa['cells_read']} cells they have both signs. A difference of that size between two starts with one training each says nothing about their sets.")
    if fa["against_scratch"]:
        n += 1
        parts = []
        for k in KS:
            for _, lr in RATES:
                x = fa["against_scratch"].get(f"{k}|{lr}")
                if x:
                    parts.append(f"k = {k}, {lr}: " + ", ".join(f"{s} {f(v['gain'])} ({v['reading']})" for s, v in x.items()))
        add(f"{n}. **(fixed) Each set against training from scratch at the same rate** (table 4; the first test's rule, from this experiment's own records). " + "; ".join(parts) + ". "
            + ("The set U and the null set have the same word in every cell; " if not fa["hangs_on_the_draw_at"] else f"The set U and the null set have two different words at {'; '.join(fa['hangs_on_the_draw_at'])}; ")
            + "the two draws' gains differ by D. " + share_of_the_gain(fa) + "These rows are no reading of this experiment about gains: they were made so that the size of a draw can be held against "
            "the size of a gain. They are not pooled with the third few-label experiment, which measures such gains with rules of its own and whose tables I have not seen.")
    if fa["earlier"]:
        n += 1
        e = fa["earlier"]
        inside_u = sum(abs(e[key]["minus_U"]) < fa["W"][key] for key in e)
        inside_n = sum(abs(e[key]["minus_null"]) < fa["W"][key] for key in e)
        add(f"{n}. **(fixed) The earlier set of other eyes** (table 5; no word). With no label it lies {f(z['earlier_minus_U']['mean'])} above U and {f(z['earlier_minus_null']['mean'])} above the null set. After labels: "
            + "; ".join(f"k = {key.split('|')[0]}, {key.split('|')[1]}: {f(x['minus_U'])} against U, {f(x['minus_null'])} against null" for key, x in e.items())
            + f". Its two trainings lie {min(abs(x['within']) for x in e.values()):.4f} to {max(abs(x['within']) for x in e.values()):.4f} apart after labels ({a(z['earlier_within'])} with no label). |Earlier minus U| is smaller than W of the pair in {inside_u} of {len(e)} cells, |earlier minus null| in {inside_n} of {len(e)}. "
            f"The largest of these differences after labels is {max(max(abs(x['minus_U']), abs(x['minus_null'])) for x in e.values()):.4f}"
            + (", under the floor." if max(max(abs(x["minus_U"]), abs(x["minus_null"])) for x in e.values()) < fa["floor"] else ", AT OR ABOVE THE FLOOR.")
            + " This third draw differs in its eyes too, in the stage that built it and in its label fraction (0.0833 against 0.0768); nothing is read from it.")
    if rc:
        n += 1
        w = fa["welch"]
        add(f"{n}. **(fixed) The Welch test of the per-training means and the rough count of draws.** "
            + ("Welch test, null against U, three trainings each: " + "; ".join(f"k = {key.split('|')[0]}, {key.split('|')[1]}: t = {x['t']:+.2f}, {x['df']:.1f} df, p = {x['p_two_sided']:.2f}" for key, x in w.items())
               + f". The smallest p is {min(x['p_two_sided'] for x in w.values()):.2f}"
               + (" (none under 0.05): by this test too the two draws do not differ by more than their trainings scatter. " if min(x["p_two_sided"] for x in w.values()) > 0.05 else
                  " (UNDER 0.05 in " + ", ".join(f"k = {key.split('|')[0]}, {key.split('|')[1]}" for key, x in w.items() if x["p_two_sided"] <= 0.05) + "): there the two draws differ by more than their trainings scatter, "
                  "whatever the size; the test is no reading. ")
               if w else "No Welch test is given: no cell has three trainings of each set. ")
            + "The rough count of draws per set that a comparison would need for a difference of 0.010, IF the scatter between draws were what this one pair shows: "
            + (f"{next(iter(set(fa['rough_count'].values())))} in every cell" if len(set(fa["rough_count"].values())) == 1 else "; ".join(f"k = {key.split('|')[0]}, {key.split('|')[1]}: {x}" for key, x in fa["rough_count"].items()))
            + ". One pair gives that scatter with one degree of freedom, and the count can be wrong by a large factor either way (addendum 4.7); I would not plan with it.")
    n += 1
    ceil = sorted(doc["ceilings"])
    from_scratch = [x for x in ceil if x.endswith("__scratch")]
    others = [x for x in ceil if x not in from_scratch]
    slow_scratch = sorted((x for x in from_scratch if "__slow__" in x), key=lambda x: int(x.split("__k")[1].split("__")[0]))
    add(f"{n}. **(fixed: named, scores stand as measured) Ceilings and thresholds.** {len(ceil)} of the {doc['trainings_with_a_record']} trained networks have a ceiling in their output"
        + (f": {len(from_scratch)} trainings from scratch ({len(slow_scratch)} of them at 0.0003: {'; '.join(x.removeprefix('draws__slow__octa500_3m__unet__k').removesuffix('__scratch').replace('__d', ', draw ').join(('k = ', '')) for x in slow_scratch) or 'none'})" if from_scratch else "")
        + (f" and {len(others)} others ({', '.join(x.removeprefix('draws__') for x in others)})" if others else "")
        + f". {len(doc['nothing_marked'])} runs mark nothing on a validation picture; {len(doc['thresholds_at_the_end_of_the_harness_grid'])} thresholds sit at an end of the harness's grid"
        + (f"; the wider grid gives another word for null minus U in {sum('OTHER WORD ON THE WIDER GRID' in m for m in fa['marks'].values())} cells. " if rc else ". ")
        + ("" if not ceil else "A ceiling touches the rows against scratch (table 4) and no row of null minus U, where no arm is a training from scratch." if not others else
           "THE CEILINGS IN NETWORKS THAT STARTED FROM A SAVED NETWORK touch their cells of null minus U or of the earlier set; their scores stand as measured."))
    n += 1
    add(f"{n}. **(after the numbers) What I would add for whoever plans the next comparison.** "
        + ("(a) On this test and with this network, what a later few-label comparison needs first is a SECOND TRAINING of every start, before a second draw: "
           f"two trainings of one draw lie {fa['smallest_W']:.4f} to {fa['largest_W']:.4f} apart after labels (the largest pair of each cell), the two draws {fa['largest_abs_D']:.4f} at most. "
           "One null pair stays beside it, as the addendum says: one pair cannot show that no draw matters. "
           if fa["cells_read"] and fa["D_smaller_than_W_in"] == fa["cells_read"] else
           f"(a) The two draws lie nearer to each other than two trainings of one draw in {fa['D_smaller_than_W_in']} of {fa['cells_read']} cells; a later few-label comparison needs both a second training and a second draw of every start. ")
        + "(b) That holds for OCTA-500 alone. On ROSE-1 deep the same re-draw moved the score with no label by 8 points of cl-F1 (the check of the tree experiment), twenty times what it moved here; "
        "whether labels wash that out is not known, and I would run this same design there before a ranking of simulated sets is read from that test. "
        "(c) The difference with no label stays what the tree experiment's check found: a comparison of sets WITHOUT real labels needs null pairs; this experiment says nothing against that. "
        "(d) A null set that re-draws the capillaries and keeps the traits that the bed generator adds to an eye would say which part of a re-draw carries the difference with no label; here it could not be made.")
    return "\n".join(L)


def changed(doc: dict, extra: dict) -> str:
    L = [
        "- **The rules: nothing.** The addendum is the file that was fixed at 11:45:38 UTC (read-only since; its SHA-256 is in every one of the "
        f"{doc['trainings_with_a_record'] + doc['readings_with_no_label']} records). No run was repeated, no start exchanged, no k, draw, rate, arm or cell added, no threshold rule changed, no block run out of its order. "
        + ("No job failed, none gave way to another process and none had to be run again." if not extra["failed"] and not extra["gave_way"] else
           f"{extra['failed']} jobs failed and {extra['gave_way']} gave way to another process in their first seconds; each was run again from its start and gives the record of its cell (same draw, same seed)."),
        "- **The code that makes a number of a run: nothing.** `fd_core.py`, `fd_run_one.py`, `fd_plan.py`, `fd_paths.py`, `fd_guards.py`, `fd_machine.py` and the harness's files carry in every record the SHA-256 of the files as they lie now "
        f"({doc['code_versions_among_the_records']} version of the code among the records); the queue (`dr_queue.py`) is the file whose SHA-256 the planted tests hold.",
        "- **The table maker: nothing after a score.** `dr_tables.py` was last written at 11:50:51 UTC, before the first job that loaded PyTorch (11:51:30) and before the first score of this experiment (block z, 11:52:47).",
        "- **Written by the first builder after the first scores were there** (block z at 11:52:58; the planted cell at 11:54:35) **and before any cell had a reading** (the first, k = 5 with two trainings, at 12:44:39): "
        "the second computation `dr_check.py` (11:57:34; by the first builder's log two slips in it were found on an empty folder and mended, and a tolerance of its comparison of t and its degrees of freedom was widened "
        "from 1e-12 to a millionth of their size), the planted tests of the tables `dr_tests_tables.py` (11:57:52; by the same log the expected numbers of one Welch example had been typed wrongly and were replaced by the library's), the answer maker `dr_answer.py` (11:59:16) with the sentences "
        "of the addendum's section 5 for each outcome, and the parts of this answer that do not hang on a result (sections 1, 2 and 7; 12:00:05). So the code that prints the reading existed before the reading.",
        "- **Written by the second builder after the readings of k = 5 and k = 1 with two trainings were known** (from the first builder's log, 12:45 and 13:27): a third computation `dr_recount.py` and its planted cases "
        "`dr_recount_planted.py` (14:03 to 14:07 UTC; two slips of mine in them, found by the planted cases and mended before the recount was used: `log.md`, entry of 14:07), and `dr_finish.py`, which puts this answer together.",
        "- **Written after all numbers were seen:** the sentences of 'In short', of section 6 (the description; its points say which of them the addendum had fixed), of this section and of section 9. Their numbers are taken from "
        "`results.json` by code (`answer_facts.json` holds them), and their comparing words are computed from those numbers.",
        "- **Two places where the code reads a sentence of the addendum in one of two possible ways** (written into the table maker before any score, so not a change, but a reader should know): "
        "the mark NEAR asks that a value of D without one validation image 'passes conditions (2) and (3)', and both of the first builder's computations also ask that it has the sign of the mean; "
        f"and the marks hold D without one image against the W of all ten images. {extra['marks_note']}",
        "- **Sentences of sections 1, 2, 3 and 7 that the first builder wrote before the results** were kept. I added: the two builders (head), the third computation (head and section 4), under section 3 that nothing was cut, "
        "the turns of the queues and the paragraph on the code, and at the end of section 5 the rest of the addendum's sentences for the outcome, in its words.",
    ]
    return "\n".join(L)


def owner(doc: dict, plan: dict, fa: dict) -> str:
    rc = read_cells(doc)
    z = doc["zero_label"]
    if not (fa["all_nothing"] and z):
        parts = [f"With {labels(k)}: {doc['after_k'][str(k)]['word']}." for k in KS]
        return ("The outcome is not the same at every number of labels, so there is no one sentence. " + " ".join(parts) + " Section 5 says for each what the rule that was fixed beforehand makes of it: where the draws differ, "
                "simulated sets cannot be ranked from one draw each at that number of labels; where no difference can be read, a difference of a point or more between two simulated starts can still be read from one draw each. "
                "One pair of draws, one test, ten validation images and one small network: section 7.")
    dmax, wmin, wmax = fa["largest_abs_D"], fa["smallest_W"], fa["largest_W"]
    smallest_read = min(x for x in fa["smallest_read_difference_of_the_first_test"].values() if x is not None)
    hang = fa["hangs_on_the_draw_at"]
    nearer = fa["D_smaller_than_W_in"] == fa["cells_read"]
    return (
        "**Does it still matter which draw of the simulated set the network saw?** On this test and with this pair of draws: not by an amount that can be read. Before any real label, the networks that had seen the second draw "
        f"of the same simulated eyes scored on average {pt(fa['D_0'])} of a point of Dice {'above' if fa['D_0'] > 0 else 'below'} those that had seen the first (a point is 0.01). After one, five or twenty real labelled images "
        f"the two groups lie within {pt(dmax)} of a point of each other at both learning rates, sometimes one ahead and sometimes the other "
        f"(the three choices of the labelled images agree on which is ahead in {fa['one_sign_over_the_draws_in']} of the {fa['cells_read']} cells). "
        + (f"That is less than the farthest two of three pre-trainings on the very SAME pictures lie apart after the same labels ({pt(wmin)} to {pt(wmax)} of a point), " if nearer else
           f"The farthest two of three pre-trainings on the very SAME pictures lie {pt(wmin)} to {pt(wmax)} of a point apart after the same labels, ")
        + "and several times less than the one point that the few-label tables ask for before they read a difference. A few real labels wash this re-draw out. "
        + earlier_for_the_owner(fa, z) + "\n\n"
        "**What that means for comparing one simulated set with another.** "
        f"(1) A difference of a point or more between two simulated starts after a few labels, like the ones the first few-label test reads on OCTA-500 (the smallest of them is {pt(smallest_read)} points), is not explained away by "
        "the draw: this pair gives no reason against reading it from one draw of each set. "
        "(2) Under a point the tables read nothing, as before. This experiment shows what such a small difference can be made of: two pre-trainings on the very same pictures end up to "
        f"{pt(wmax)} of a point apart after the same labels, so a difference of that size between two starts that had one training each need not come from their sets at all. What I would do: give every start a "
        "second training before giving it a second draw, and keep one null pair beside any later comparison. "
        + ("(3) 'Does a simulated start beat training from scratch?' got the same answer for both draws at every number of labels and at both rates. " if not hang else
           f"(3) 'Does a simulated start beat training from scratch?' got two different answers for the two draws at {'; '.join(hang)}. ")
        + "(4) Without real labels nothing changes: there the draw moves the score by about as much as the kinds of eyes differ (the check of the tree experiment), and sets have to be compared against null pairs.\n\n"
        "**How far to trust it.** It is one pair of draws: it shows that THIS re-draw is washed out, not that every re-draw is, and it gives no measure of how much draws scatter. It is one test: on ROSE-1 deep the same re-draw moved "
        "the score with no label twenty times as much, and nobody has looked at what labels do to that. Ten validation images of a provisional copy of OCTA-500, three choices of the labelled images, one small network. "
        "The second draw re-draws more than the capillaries (the traits that the bed generator adds to an eye, and the noise). The rules were written after the tree experiment and the first few-label test had been seen, "
        "on the same validation images. No test part was opened. Both builders are AI models, and the independent check of this stage has not been made yet."
    )


def reading_more(doc: dict) -> str:
    """Sentences that the addendum (section 5) fixed for an outcome and that the first builder's reading() leaves out; in the addendum's words."""
    nothing = [k for k in KS if doc["after_k"][str(k)]["word"].startswith("no difference")]
    differ = [k for k in KS if doc["after_k"][str(k)]["word"].startswith("the draws differ")]
    L = []
    if nothing:
        L.append(f"- **The rest of what the addendum fixed for 'no difference that can be read after k labels'** (k = {', '.join(str(k) for k in nothing)}; section 5, in its words): a difference between two simulated starts "
                 "that passes the first test's rule 'is larger than what this re-draw moved'; 'D, its range and the first test's differences between kinds of starts stand beside the word' (tables 1 and 6), 'and where |D| is as "
                 "large as a difference that a few-label table reads between two kinds of starts, the answer says so in its description' (section 6, point 2); a later comparison 'keeps at least one null pair beside it, as "
                 "`FOR_THE_FINAL_COMPARISON.md` (item 10) asks'.")
    if differ:
        L.append(f"- **The rest of what the addendum fixed for 'the draws differ after k labels'** (k = {', '.join(str(k) for k in differ)}; section 5, in its words): 'A difference between two simulated starts in a few-label table "
                 "at that k is no difference of the sets unless it is held against draws of each set'; a later comparison at that k needs 'at least three' draws of every set, 'so that a scatter between draws exists at all', "
                 "'and its floor from that scatter; the rough count of 4.7 is given beside' (table 7).")
    L.append("- **Fixed for every outcome** (section 5, in its words): 'One pair of draws cannot give the scatter between draws. It says whether a difference of this size is there between these two; a third draw may lie farther "
             "off or nearer.' The earlier set is described beside the pair for that reason, 'and nothing is read from it'. 'The null set re-draws more than the capillaries': a difference that is read 'is a difference between two "
             "draws of bed, added traits, noise and threshold pictures together; this experiment cannot say which of them carries it.'")
    return "\n".join(L)


def earlier_for_the_owner(fa: dict, z: dict) -> str:
    """One plain sentence on the third set, of other eyes (a description; not part of the rule)."""
    e = fa["earlier"]
    if not e:
        return ""
    far = max(max(abs(x["minus_U"]), abs(x["minus_null"])) for x in e.values())
    return (f"A third set of the same recipe on other simulated eyes, which stood {pt(z['earlier_minus_U']['mean'])} of a point {'above' if z['earlier_minus_U']['mean'] > 0 else 'below'} the first before any label, "
            f"lies within {pt(far)} of a point of both draws after labels (it is described, not part of the rule).")


def recount_block(rec: dict | None, planted: dict | None) -> str:
    if rec is None:
        return "A third computation (`code/dr_recount.py`) was not run."
    text = (f"A third computation (`code/dr_recount.py`, by the second builder: written from the text of the addendum, plain dictionaries, the library's Welch test; it imports nothing of this folder): "
            f"{rec['trainings_with_a_record']} trainings; differences to results.json: {len(rec['differences_to_results_json'])}")
    if planted is not None:
        text += (f". It was held to planted cases of its own first (`code/dr_recount_planted.py`: made-up records with a known answer, among them every word of the rule and the marks THIN and NEAR): "
                 f"{planted['holds']} of {planted['of']} hold")
    return text + "."


def marks_note(rec: dict | None) -> str:
    """Does a mark hang on how the two sentences of the addendum are read? From the third computation, which holds NEAR both ways."""
    if rec is None:
        return "Whether a mark hangs on either was not computed."
    cells = {key: c for key, c in rec["cells"].items() if c["reading"] == "made"}
    other = [key for key, c in cells.items() if c["near_without_the_sign"] != ("NEAR" in c["marks"])]
    marked = [key for key, c in cells.items() if c["marks"]]
    largest = max(abs(x) for c in cells.values() for x in c["harness_grid"]["without_one_image"])
    if other:
        return f"READ WITHOUT THE SIGN, THE MARK NEAR CHANGES in the cells {other}."
    return ("Neither changes a mark here: " + ("no cell has a mark" if not marked else f"the cells with a mark are {marked}, and NEAR is given in the same cells read either way")
            + f", and the largest |D| without one validation image is {largest:.4f}, against a floor of 0.010.")


def not_run(doc: dict, fa: dict, queue_log: str) -> str:
    ends = [x for x in queue_log.splitlines() if "queue ended (" in x]
    last = f" The queue's own last line ({ends[-1][:19]} UTC): '{ends[-1][20:].strip()}'." if ends else " The queue has no last line yet."
    if not fa["blocks_not_run"] and not fa["blocks_incomplete"]:
        return "Nothing was cut: every block of the plan was run, in the order of the addendum, within the budget." + last
    return (f"NOT RUN: the blocks {', '.join(fa['blocks_not_run']) or 'none'}; incomplete: {', '.join(fa['blocks_incomplete']) or 'none'}." + last
            + " By the addendum (section 3) nothing is run in another order to mend a cut, a cell with fewer than three draws of the labelled images gets no reading, and nothing is said about what was not run.")


def main() -> int:
    show = "--show" in sys.argv
    plan, sha = fd_plan.load()
    doc = json.loads(fd_paths.RESULTS_JSON.read_text())
    assert doc["addendum_sha256"] == sha, "the tables were made under another addendum"
    problems: list[str] = []
    newest = max((p.stat().st_mtime for p in fd_paths.RUNS.glob(fd_plan.PREFIX + "*.json")), default=0.0)
    if fd_paths.RESULTS_JSON.stat().st_mtime < newest:
        problems.append("results.json is older than the newest record: run dr_tables.py first")
    if len(list(fd_paths.RUNS.glob(fd_plan.PREFIX + "*.json"))) != doc["trainings_with_a_record"] + doc["readings_with_no_label"] + len(doc["problems"]):
        problems.append("results.json does not count the records that lie in runs/")
    check = json.loads((fd_paths.ROOT / "check.json").read_text()) if (fd_paths.ROOT / "check.json").exists() else None
    rec = json.loads((fd_paths.ROOT / "recount.json").read_text()) if (fd_paths.ROOT / "recount.json").exists() else None
    planted = json.loads((fd_paths.TESTS_OUT / "recount_planted.json").read_text()) if (fd_paths.TESTS_OUT / "recount_planted.json").exists() else None
    for name, other in (("check.json", check), ("recount.json", rec)):
        if other is None:
            problems.append(f"{name} is missing")
        elif other["differences_to_results_json"] or other["trainings_with_a_record"] != doc["trainings_with_a_record"] or other["addendum_sha256"] != sha:
            problems.append(f"{name} differs from results.json or is of another state of the records: {other['differences_to_results_json'][:3]}")
        elif other["written_utc"] < doc["written_utc"]:
            problems.append(f"{name} is older than results.json: run it again")
    if planted is not None and (planted["holds"] != planted["of"] or planted["recount_sha256"] != fd_plan.sha256_of(fd_paths.HERE / "dr_recount.py")):
        problems.append("the planted cases of the third computation do not hold for dr_recount.py as it is now: run dr_recount_planted.py again")
    rows = [json.loads(x) for x in (fd_paths.LOGS / "queue_jobs.jsonl").read_text().splitlines()]
    run = {"spent_min": sum(r["wall_s"] for r in rows if r.get("kind") not in ("tables", "compare")) / 60.0}
    extra = {"failed": sum(1 for r in rows if r.get("kind") in ("few", "zero", "tests", "compare") and not r.get("ok")), "gave_way": sum(1 for r in rows if r.get("kind") == "gave_way"),
             "marks_note": marks_note(rec)}
    fa = facts_of(doc, plan)
    src = (fd_paths.ROOT / "answer_src.md").read_text()
    blocks = {"TABLES": dr_answer.tables(doc, plan), "READING": dr_answer.reading(doc), "RUN": dr_answer.run_facts(doc), "SHA": sha,
              "CHECK": "no check.json" if check is None else f"{check['trainings_with_a_record']} trainings; differences to results.json: {len(check['differences_to_results_json'])}",
              "END": time.strftime("%H:%M", time.gmtime()), "SHORT": short(doc, plan, fa, run), "MADE_AGAIN": made_again(doc), "DESCRIPTION": description(doc, plan, fa),
              "CHANGED": changed(doc, extra), "OWNER": owner(doc, plan, fa), "RECOUNT": recount_block(rec, planted), "READING_MORE": reading_more(doc), "NOT_RUN": not_run(doc, fa, (fd_paths.LOGS / "queue.log").read_text())}
    out = src
    for name, text in blocks.items():
        out = out.replace(f"@@{name}@@", text)
    if "@@" in out:
        problems.append(f"places of answer_src.md that were not filled: {sorted({x for x in out.split('@@')[1::2]})}")
    if show:
        print(out)
        print("\nPROBLEMS: " + ("none" if not problems else "; ".join(problems)), file=sys.stderr)
        return 0 if not problems else 1
    if problems:
        print("NOT WRITTEN: " + "; ".join(problems))
        return 1
    (fd_paths.ROOT / "answer.md").write_text(out)
    (fd_paths.ROOT / "answer_facts.json").write_text(json.dumps({"written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "addendum_sha256": sha, "facts": fa, "run": run, "extra": extra}, indent=1))
    print(f"wrote {fd_paths.ROOT / 'answer.md'}: {len(out)} characters; facts in answer_facts.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
