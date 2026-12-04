"""Second half of the report writer: the sentences of the report's answers against my numbers, sections 5 to 9."""
from __future__ import annotations

import json
import re
import subprocess

import numpy as np

import mylib as L
import model as M

NUMBER = r"([-+]?\d+(?:\.\d+)?)"


def check_sentences(answers: dict, claims: list) -> dict:
    """claims: (which text, a piece of the report's sentence with {} where a number stands, my numbers). The piece is looked
    up in the text with any number at each {}; each number found is held against mine (A: printed precision; B: within 1.5
    units of the last digit; C: differs)."""
    res = {"pieces": len(claims), "found": 0, "numbers": 0, "A": 0, "B": 0, "C": 0, "not_found": [], "differ": []}
    for key, template, mine in claims:
        pat = re.escape(template).replace(r"\{\}", NUMBER)
        mt = re.search(pat, answers[key])
        if not mt:
            res["not_found"].append({"text": key, "piece": template})
            continue
        res["found"] += 1
        for g, x in zip(mt.groups(), mine):
            res["numbers"] += 1
            d = len(g.split(".")[1]) if "." in g else 0
            dev = min(abs(float(g) - x), abs(abs(float(g)) - abs(x)) if not g.startswith(("+", "-")) else 9e9) / 10.0 ** (-d)
            if dev <= 0.5 + 1e-6:
                res["A"] += 1
            elif dev <= 1.5 + 1e-6:
                res["B"] += 1
            else:
                res["C"] += 1
                res["differ"].append({"text": key, "piece": template, "report": g, "mine": round(float(x), 4)})
    return res


def write(W: list, env: dict) -> None:
    w = W.append
    v1, v2, v3, v5, v6, v7, v8 = (env[k] for k in ("v1", "v2", "v3", "v5", "v6", "v7", "v8"))
    q, mark, spread, nets, m, lohi, f3, f4, p1, u1, rng = (env[k] for k in ("q", "mark", "spread", "nets", "m", "lohi", "f3", "f4", "p1", "u1", "rng"))
    D, E = env["D"], env["E"]
    O5, inner_loss, large2, all_inner = env["O5"], env["inner_loss"], env["large2"], env["all_inner"]
    q1, q3o, q3r, q3g, q4 = env["q1"], env["q3o"], env["q3r"], env["q3g"], env["q4"]
    deep, dflt = v1["facts"]["deep"], v1["facts"]["deep_filter"]
    flt = {t: M.filter_row(t) for t in M.MASK_TESTS}
    svc_loss = [f"r2_{d}_loss_svc" for d in M.DESIGNS]
    mean = lambda v: float(np.mean(v))  # noqa: E731
    P = 100.0

    def pr(key: str, a: str, b: str, test: str) -> dict:
        return q[key][f"{a}|{b}|{test}"]

    # ------------------------------------------------------------------ the sentences of the answers against my numbers
    comp = json.loads((L.T / "out" / "structured_compact.json").read_text())
    ans = {f"Q{i + 1}": x["answer"] for i, x in enumerate(comp["questions"])}
    ans["verdict"] = comp["verdict"]
    q2i, q2r, q2g, q2s = (q[f"Q2_{k}"] for k in ("octa500_3m_inner", "rose1_svc_svc", "giarratano_svc", "octa500_3m_svc"))

    def d2(block: dict, a: str, b: str, test: str, slab: str) -> dict:
        return block[f"r2_{a}_loss_{slab}|r2_{b}_loss_{slab}|{test}"]

    gi = {d: m(f"r2_{d}_loss_inner", O5, "graders") for d in M.DESIGNS}
    oi = {d: m(f"r2_{d}_loss_inner", O5, "own") for d in M.DESIGNS}
    orose = {d: m(f"r2_{d}_loss_svc", "rose1_svc", "own") for d in M.DESIGNS}
    grose = {d: m(f"r2_{d}_loss_svc", "rose1_svc", "graders") for d in M.DESIGNS}
    osvc = {d: m(f"r2_{d}_loss_svc", O5, "own") for d in M.DESIGNS}
    gsvc = {d: m(f"r2_{d}_loss_svc", O5, "graders") for d in M.DESIGNS}
    cross = [d2(q2g, a, b, "giarratano", "svc") for a in ("units", "lobules") for b in ("sprouts", "fitted")]
    ul, us, uf, ls, lf = (d2(q2i, a, b, O5, "inner") for a, b in (("units", "lobules"), ("units", "sprouts"), ("units", "fitted"), ("lobules", "sprouts"), ("lobules", "fitted")))
    ufs = d2(q2s, "units", "fitted", O5, "svc")
    real_val = lambda tags: P * (1.0 - mean([m(t, O5, "marks_real") for t in tags]) / mean([m(t, O5, "marks_val") for t in tags]))  # noqa: E731
    rec_g = lambda tags: mean([mean(M.set_row(t, O5)["cl_recall_graders"]) for t in tags])  # noqa: E731
    cld = lambda t: mean(M.set_row(t, O5)["cldice_own"])  # noqa: E731
    dv = {d: deep[f"r2_{d}_loss_dvc"] for d in M.DESIGNS}
    pe, pp_, dn, dk = deep["pilot_units_export_dvc"], deep["pilot_units_physics_dvc"], deep["nullcurves"], deep["kreitner"]
    x5 = lambda a, b, test: pr("Q5", f"r2_units_{a}", f"pilot_units_{b}", test)  # noqa: E731
    claims = [
        ("Q1", "by {} points of Dice when both mark what the graders mark and by {} points when each stands at its own threshold", [q1["graders"]["mean"], q1["row"]["mean"]]),
        ("Q1", "every one of the {} pairings", [q1["pairings"]]),
        ("Q1", "the inner networks mark {} of a real image and the superficial ones {}, where the graders mark {} and both mark their label's {} on their own pictures; moved to equal marked fractions the two are {} points apart",
         [q1["marks_real_a"]["mean"], q1["marks_real_b"]["mean"], m(inner_loss[0], O5, "graders_mark"), mean([m(t, O5, "label_val") for t in inner_loss]), q1["equal"]["mean"]]),
        ("Q1", "its two trainings lie {} points apart in the rows); the smallest of the 16 differences is still {} in the rows and {} at the graders' fraction",
         [abs(spread["octa500_3m superficial sets (the other slab)"]["sets"]["r2_lobules_loss_svc"]["row"]), q1["row"]["min"], q1["graders"]["min"]]),
        ("Q1", "still mark {} % less on real images than on their own pictures ({}), and {} % less than the graders",
         [real_val(inner_loss), mean([m(t, O5, "marks_val") for t in inner_loss]), P * (1.0 - mean([m(t, O5, "marks_real") for t in inner_loss]) / m(inner_loss[0], O5, "graders_mark"))]),
        ("Q2", "at the graders' fraction the four lie within {} points (sprouts {}, lobules {}), which is what two trainings of one set differ by ({})",
         [P * (max(gi.values()) - min(gi.values())), gi["sprouts"], gi["lobules"], q["Q2_octa500_3m_inner__summary"]["graders"]["yardstick"]]),
        ("Q2", "lobules stands {} points under units ({} to {} over the four pairings), {} under sprouts and {} under fitted, because its networks mark less of a real image ({} against {}); with the networks marking equally much that is {}",
         [ul["row"]["mean"], ul["row"]["min"], ul["row"]["max"], -ls["row"]["mean"], -lf["row"]["mean"], m("r2_lobules_loss_inner", O5, "marks_real"), m("r2_units_loss_inner", O5, "marks_real"), ul["equal"]["mean"]]),
        ("Q2", "within {} points at the graders' fraction and within {} in the rows (lobules {}, sprouts {})",
         [P * (max(grose.values()) - min(grose.values())), P * (max(orose.values()) - min(orose.values())), orose["lobules"], orose["sprouts"]]),
        ("Q2", "stand {} to {} points above sprouts and fitted at the graders' fraction (every pairing between {} and {}; two trainings of one set differ by up to {}) and {} to {} in the rows",
         [min(c["graders"]["mean"] for c in cross), max(c["graders"]["mean"] for c in cross), min(c["graders"]["min"] for c in cross), max(c["graders"]["max"] for c in cross),
          q["Q2_giarratano_svc__summary"]["graders"]["yardstick"], min(c["row"]["mean"] for c in cross), max(c["row"]["mean"] for c in cross)]),
        ("Q2", "({} and {} against {} and {}; the rater {})", [m("r2_sprouts_loss_svc", "giarratano", "marks_real"), m("r2_fitted_loss_svc", "giarratano", "marks_real"), m("r2_units_loss_svc", "giarratano", "marks_real"),
                                                             m("r2_lobules_loss_svc", "giarratano", "marks_real"), m("r2_units_loss_svc", "giarratano", "graders_mark")]),
        ("Q2", "in the rows, {} points (units {}, fitted {}), but one of these sets, lobules, lies {} points apart",
         [P * (max(osvc.values()) - min(osvc.values())), osvc["units"], osvc["fitted"], abs(spread["octa500_3m superficial sets (the other slab)"]["sets"]["r2_lobules_loss_svc"]["row"])]),
        ("Q2", "units over fitted, {} ({} to {}), and at the graders' fraction it is {} and the four lie within {}",
         [ufs["row"]["mean"], ufs["row"]["min"], ufs["row"]["max"], ufs["graders"]["mean"], P * (max(gsvc.values()) - min(gsvc.values()))]),
        ("Q3", "\"all\" minus \"loss\" {} ({} to {}) points of Dice at the networks' own thresholds and {} ({} to {}) at the graders' fraction; the \"all\" networks mark {} against {} of a real image for the \"loss\" networks (graders {})",
         [q3o["row"]["mean"], q3o["row"]["min"], q3o["row"]["max"], q3o["graders"]["mean"], q3o["graders"]["min"], q3o["graders"]["max"], q3o["marks_real_a"]["mean"], q3o["marks_real_b"]["mean"], m(inner_loss[0], O5, "graders_mark")]),
        ("Q3", "Giarratano: {} ({} to {}) and {} ({} to {}); here \"all\" marks less, {} against {} (the rater {})",
         [q3g["row"]["mean"], q3g["row"]["min"], q3g["row"]["max"], q3g["graders"]["mean"], q3g["graders"]["min"], q3g["graders"]["max"], q3g["marks_real_a"]["mean"], q3g["marks_real_b"]["mean"], m("r2_units_loss_svc", "giarratano", "graders_mark")]),
        ("Q3", "ROSE-1 superficial: {} ({} to {}) in the rows and {} ({} to {}) at the graders' fraction; \"all\" marks more, {} against {} (graders {})",
         [q3r["row"]["mean"], q3r["row"]["min"], q3r["row"]["max"], q3r["graders"]["mean"], q3r["graders"]["min"], q3r["graders"]["max"], q3r["marks_real_a"]["mean"], q3r["marks_real_b"]["mean"], m("r2_units_loss_svc", "rose1_svc", "graders_mark")]),
        ("Q4", "by {} points of Dice at their own thresholds ({} to {} over {} pairings) and by {} with both at the graders' fraction ({} to {}); it marks {} of a real image where the pilot's marks {} and the graders {}",
         [q4["row"]["mean"], q4["row"]["min"], q4["row"]["max"], q4["pairings"], q4["graders"]["mean"], q4["graders"]["min"], q4["graders"]["max"], q4["marks_real_a"]["mean"], q4["marks_real_b"]["mean"], m(inner_loss[0], O5, "graders_mark")]),
        ("Q4", "the difference is the same ({} and {})", [q4["row_val"]["mean"], q4["graders_val"]["mean"]]),
        ("Q4", "stand at {} to {} at their own thresholds: above the best filter ({}; on the validation part {} to {} against {}) and above the earlier simulator's pictures with stroke labels ({})",
         [min(m(t, O5, "own") for t in large2), max(m(t, O5, "own") for t in large2), flt[O5]["whole"], min(m(t, O5, "own_val") for t in large2), max(m(t, O5, "own_val") for t in large2), flt[O5]["val"], m("kreitnerstroke", O5, "own")]),
        ("Q4", "in clDice ({} to {}) they are above the filter ({}) and not above the earlier simulator's rows ({}; with stroke labels {})",
         [min(cld(t) for t in large2), max(cld(t) for t in large2), flt[O5]["cldice"], cld("kreitner"), cld("kreitnerstroke")]),
        ("Q4", "its networks mark {} % less on real images than on their own pictures, as those of the pilot's label do ({} %)", [real_val(large2), real_val(["r2_units_loss_inner", "r2_sprouts_loss_inner"])]),
        ("Q4", "(cl-rec@3 {} against {})", [rec_g(large2), rec_g(["r2_units_loss_inner", "r2_sprouts_loss_inner"])]),
        ("Q5", "stands at {} and {} points (their own thresholds, the graders' fraction) in the form \"loss\" and at {} and {} in the form \"all\"",
         [x5("loss_inner", "export_svc", O5)["row"]["mean"], x5("loss_inner", "export_svc", O5)["graders"]["mean"], x5("all_inner", "export_svc", O5)["row"]["mean"], x5("all_inner", "export_svc", O5)["graders"]["mean"]]),
        ("Q5", "cl-F1@3 {} against {} and {}, with {} of the marks in the graders' zone against {} and {}",
         [dv["units"]["own"], pe["own"], pp_["own"], dv["units"]["share_in_zone_colleagues_formula"], pe["share_in_zone_colleagues_formula"], pp_["share_in_zone_colleagues_formula"]]),
        ("Q5", "OCTA-500 {} / {} and {} / {}; ROSE-1 superficial {} / {} and {} / {}; Giarratano {} / {} and {} / {})",
         [v for test in M.MASK_TESTS for form in ("loss", "all") for v in (x5(f"{form}_svc", "export_svc", test)["row"]["mean"], x5(f"{form}_svc", "export_svc", test)["graders"]["mean"])]),
        ("Q5", "under on OCTA-500 ({} / {} and {} / {}) and ahead on ROSE-1 superficial at the graders' fraction ({} / {} and {} / {})",
         [v for test in (O5, "rose1_svc") for form in ("loss", "all") for v in (x5(f"{form}_svc", "physics_svc", test)["row"]["mean"], x5(f"{form}_svc", "physics_svc", test)["graders"]["mean"])]),
        ("Q6", "score {} to {} in cl-F1@3 (units {}, lobules {}, sprouts {}, fitted {}), every one at the threshold {}",
         [min(x["own"] for x in dv.values()), max(x["own"] for x in dv.values())] + [dv[d]["own"] for d in M.DESIGNS] + [dv["units"]["threshold"]]),
        ("Q6", "the best filter has {}, the null set {}, the earlier simulator {}, and the pilot's deep sets of round 1 units had {} and {}", [dflt["whole"], dn["own"], dk["own"], pe["own"], pp_["own"]]),
        ("Q6", "{} to {} of their marks lie in the ring round the avascular zone, which is {} of an image (the pilot's networks: {} and {}; the filter {}; the null set {}), at about the graders' amount ({} to {} of an image against {}), "
               "in lines within 3 px of {} to {} of the graders' lines and within 1 px of {} to {}",
         [min(x["share_in_zone_colleagues_formula"] for x in dv.values()), max(x["share_in_zone_colleagues_formula"] for x in dv.values()), dv["units"]["zone_fraction"], pe["share_in_zone_colleagues_formula"], pp_["share_in_zone_colleagues_formula"],
          dflt["share_in_zone_colleagues_formula"], dn["share_in_zone_colleagues_formula"], min(x["marks_real"] for x in dv.values()), max(x["marks_real"] for x in dv.values()), dv["units"]["graders_mark"],
          min(x["cl_recall"] for x in dv.values()), max(x["cl_recall"] for x in dv.values()), min(x["cl_recall_t1"] for x in dv.values()), max(x["cl_recall_t1"] for x in dv.values())]),
        ("Q6", "by {} to {} points", [P * min(x["best_tried"] - x["own"] for x in dv.values()), P * max(x["best_tried"] - x["own"] for x in dv.values())]),
        ("Q6", "the null set's network has {} there", [M.of("nullcurves", "rose1_dvc")[0].rec["summary"]["zone_cl_f1"]["mean"]]),  # the number is the zone's F1; the sentence speaks of what separates inside the zone
        ("Q6", "and {} points under the three round 2 designs at the fraction of the graders' lines", [P * (mean([dv[d]["graders"] for d in ("lobules", "sprouts", "fitted")]) - dv["units"]["graders"])]),
        ("verdict", "the inner sets score {} to {} in the form \"loss\" and {} to {} in the form \"all\"; the best filter has {} ({} on the validation part), the earlier simulator {} and its pictures with stroke labels {}",
         [min(oi.values()), max(oi.values()), min(m(t, O5, "own") for t in all_inner), max(m(t, O5, "own") for t in all_inner), flt[O5]["whole"], flt[O5]["val"], m("kreitner", O5, "own"), m("kreitnerstroke", O5, "own")]),
        ("verdict", "Their networks mark {} to {} of an image where the graders mark {}; taken down to the graders' amount, which no simulator can do without real labels, they stand at {} to {}, where the earlier simulator has {} and its stroke-label row {}",
         [min(m(t, O5, "marks_real") for t in inner_loss + all_inner), max(m(t, O5, "marks_real") for t in inner_loss + all_inner), m(inner_loss[0], O5, "graders_mark"), min(m(t, O5, "graders") for t in inner_loss + all_inner),
          max(m(t, O5, "graders") for t in inner_loss + all_inner), m("kreitner", O5, "graders"), m("kreitnerstroke", O5, "graders")]),
        ("verdict", "the label rule {} / {} (Q4), the slab {} / {} (Q1), the form {} / {} (Q3), the pattern at most {} / {}",
         [q4["row"]["mean"], q4["graders"]["mean"], q1["row"]["mean"], q1["graders"]["mean"], q3o["row"]["mean"], q3o["graders"]["mean"], P * (max(oi.values()) - min(oi.values())), P * (max(gi.values()) - min(gi.values()))]),
        ("verdict", "on the validation part by {} to {} points at its own threshold and by {} to {} at the graders' fraction, and at the earlier simulator's level ({} to {} points in the rows, {} to {} at the graders' fraction)",
         (lambda tags: [P * min(flt["rose1_svc"]["val"] - m(t, "rose1_svc", "own_val") for t in tags), P * max(flt["rose1_svc"]["val"] - m(t, "rose1_svc", "own_val") for t in tags),
                        P * min(flt["rose1_svc"]["val"] - m(t, "rose1_svc", "graders_val") for t in tags), P * max(flt["rose1_svc"]["val"] - m(t, "rose1_svc", "graders_val") for t in tags),
                        P * min(m(t, "rose1_svc", "own") - m("kreitner", "rose1_svc", "own") for t in tags), P * max(m(t, "rose1_svc", "own") - m("kreitner", "rose1_svc", "own") for t in tags),
                        P * min(m(t, "rose1_svc", "graders") - m("kreitner", "rose1_svc", "graders") for t in tags), P * max(m(t, "rose1_svc", "graders") - m("kreitner", "rose1_svc", "graders") for t in tags)])(
             [t for t in M.tags_of("rose1_svc") if t.startswith("r2_")])),
    ]
    if v8:
        w8 = v8["means"]
        best_t, worst_t, twin_t = v8["tags"]
        claims += [
            ("Q4", "(error analysis: {} of the label's area on vessels drawn 3 to 4 px wide is marked, against {}", [w8[best_t]["own"]["label_area_3_to_5px_marked"], w8[twin_t]["own"]["label_area_3_to_5px_marked"]]),
            ("verdict", "At their own thresholds {} to {} of their marks' centre line is off the label, and they miss {} (best inner set) to {} (worst)",
             [min(w8[t]["own"]["line_marked_not_labelled"] for t in v8["tags"]), max(w8[t]["own"]["line_marked_not_labelled"] for t in v8["tags"]), w8[best_t]["own"]["line_labelled_missed"], w8[worst_t]["own"]["line_labelled_missed"]]),
            ("verdict", "({} of the label's area on vessels drawn 3 to 4 px wide is marked, against {})", [w8[twin_t]["own"]["label_area_3_to_5px_marked"], w8[best_t]["own"]["label_area_3_to_5px_marked"]]),
        ]
    sent = check_sentences(ans, claims)
    (L.OUT / "v9_sentences.json").write_text(json.dumps(sent, indent=1))
    # the line of section 1 on the summary is replaced by what was found
    for i, line in enumerate(W):
        if line.startswith("- **The summary.**"):
            W[i] = (f"- **The summary and the sentences.** The six answers, the six paragraphs on size and the verdict of the summary that was sent (`out/structured_compact.json`) are, character for character, in `results.md`. "
                    f"{sent['pieces']} pieces of those sentences that carry numbers (the sizes, ranges, marked shares and bars of the six answers and of the verdict) were looked up with my own numbers in their place: {sent['found']} are found, and of their "
                    f"{sent['numbers']} numbers {sent['A']} agree at the printed precision, {sent['B']} within 1.5 units of the last digit, {sent['C']} differ"
                    + ("" if not sent["differ"] and not sent["not_found"] else " (" + "; ".join([f"report {d['report']}, mine {d['mine']}: \"{d['piece'][:60]}...\"" for d in sent["differ"]] + [f"not found: \"{d['piece'][:60]}...\"" for d in sent["not_found"]]) + ")")
                    + " (`out/v9_sentences.json`). One of those numbers agrees only when it is read as another quantity than its sentence names (section 6, point 6 (e)).")

    # ------------------------------------------------------------------ 5. the questions
    w("## 5. The six questions (task 5)")
    w("")
    w("`v6_effects.py` on `model.py`. For every pair of sets: the difference at the networks' own thresholds and at the graders' fraction with its range over the pairings of the trainings, beside the yardstick "
      "(the farther two trainings of one of the two sets, by the same reading); the difference with both marking equally much; the difference on the validation part of the real set alone; and what else differs between the two sets.")
    w("")
    w("### 5.0 What two trainings of one set differ by")
    w("")
    w("| kind of set | sets with two trainings | rows: largest / median distance | rows: SD of one training (without the largest distance) | graders' fraction: largest / median | graders' fraction: SD of one training (without the largest) | equal marked fractions: largest |")
    w("|---|---|---|---|---|---|---|")
    names = {"octa500_3m inner sets": "OCTA-500, inner sets (the slab of the test)", "octa500_3m superficial sets (the other slab)": "OCTA-500, superficial sets (the other slab)",
             "rose1_svc": "ROSE-1 superficial", "giarratano": "Giarratano"}
    for k, o in spread.items():
        w(f"| {names[k]} | {o['n']} | {o['row']['largest']:.1f} / {o['row']['median']:.1f} | {o['row']['sd_of_one_training']:.2f} ({o['row']['sd_of_one_training_without_the_largest']:.2f}) | "
          f"{o['graders']['largest']:.1f} / {o['graders']['median']:.1f} | {o['graders']['sd_of_one_training']:.2f} ({o['graders']['sd_of_one_training_without_the_largest']:.2f}) | {o['equal']['largest']:.1f} |")
    w("")
    si, ss = spread["octa500_3m inner sets"], spread["octa500_3m superficial sets (the other slab)"]
    w(f"- The report reads every difference against the farther two trainings of one of the two sets and says that two draws give a range, not a bound. Pooled over the sets of a kind the distances give more: an inner set on OCTA-500 repeats with an SD of "
      f"{si['row']['sd_of_one_training']:.2f} points in the rows and {si['graders']['sd_of_one_training']:.2f} at the graders' fraction ({si['n']} sets), so the mean of two trainings of one inner set against that of another is known to about a quarter of a point. "
      f"A point between two inner sets is therefore not nothing by the spread; it is \"nothing\" by the report's convention, which I keep.")
    w(f"- One set of {sum(o['n'] for o in spread.values())} is unsteady: `r2_lobules_loss_svc` on OCTA-500, {ss['row']['largest']:.1f} points between its two trainings in the rows, {ss['graders']['largest']:.1f} at the graders' fraction, {abs(ss['sets']['r2_lobules_loss_svc']['equal']):.1f} with both marking equally much "
      f"(they mark {ss['sets']['r2_lobules_loss_svc']['marks_real'][0]:.3f} and {ss['sets']['r2_lobules_loss_svc']['marks_real'][1]:.3f} of a real image). It is a superficial set read on the other slab. "
      + ("Its first training was made again from scratch and is the record bit for bit (section 3)." if len(v3) > 1 and v3[1]["images_identical_in_every_score"] == v3[1]["images"] else "Both records are made again from their weights to the last digit (section 2).")
      + " The inner sets, on which Q2, Q3 and Q4 rest for OCTA-500, show nothing of the kind.")
    w("")

    def pair_table(rows: list) -> None:
        w("| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |")
        w("|---|---|---|---|---|---|---|---|---|")
        for o in rows:
            ok = lambda r: "-" if o[r]["yardstick"] is None else ("yes" if o["same_sign_in_every_pairing"][r] and min(abs(o[r]["min"]), abs(o[r]["max"])) > o[r]["yardstick"] else "no")  # noqa: E731
            w(f"| `{o['a']}` minus `{o['b']}` | {o['test']} | {rng(o, 'row')} | {u1(o['row']['yardstick'])} | {rng(o, 'graders')} | {u1(o['graders']['yardstick'])} | {o['equal']['mean']:+.1f} | "
              f"{o['row_val']['mean']:+.1f} / {o['graders_val']['mean']:+.1f} | {ok('row')} / {ok('graders')} |")
        w("")

    def else_table(rows: list, labels: dict) -> None:
        w("| a / b | pictures trained on (and for the threshold) | the label files | label marks, training pictures: a / b | label marks, validation pictures: a / b | mean grey of the training pictures (0 to 255): a / b | networks mark on real images: a / b |")
        w("|---|---|---|---|---|---|---|")
        for o in rows:
            a, b = o["sets"]["a"], o["sets"]["b"]
            grey = f"{a['grey_mean_train']:.0f} / {b['grey_mean_train']:.0f}" if "grey_mean_train" in a and "grey_mean_train" in b else (f"{a['grey_mean_train']:.0f} / not measured" if "grey_mean_train" in a else "-")
            w(f"| `{o['a']}` / `{o['b']}` ({o['test']}) | {a['n_train']} (9) / {b['n_train']} ({b['n_select']}) | {labels.get(o['a'] + '|' + o['b'] + '|' + o['test'], '')} | {a['label_fraction_train']:.3f} / {b['label_fraction_train']:.3f} | "
              f"{a['label_fraction_val']:.3f} / {b['label_fraction_val']:.3f} | {grey} | {a['marks_real']:.3f} / {b['marks_real']:.3f} |")
        w("")

    # ---- Q1
    w("### 5.1 Q1, the slab: stands")
    w("")
    rows = list(q["Q1"].values()) + list(q["Q1_all"].values())
    pair_table(rows)
    lab = {}
    for o in rows:
        d, form = o["a"].split("_")[1], o["a"].split("_")[2]
        x = D["large_label_inner_against_svc"][f"{d}_{form}"]
        lab[f"{o['a']}|{o['b']}|{o['test']}"] = f"`large`: the same file in {x['eyes_identical']} of {x['of']} eyes, Dice {x['dice_mean']:.3f} over all"
    else_table(rows, lab)
    w(f"- **Does the answer follow?** Yes. Inner minus superficial is positive in every one of the {q1['pairings']} pairings at every reading: {rng(q1, 'row')} in the rows, {rng(q1, 'graders')} at the graders' fraction, {rng(q1, 'equal')} with both marking equally much, "
      f"{q1['row_val']['mean']:+.1f} and {q1['graders_val']['mean']:+.1f} on the ten validation eyes.")
    lo = pr("Q1", "r2_lobules_loss_inner", "r2_lobules_loss_svc", O5)
    w(f"- **Against the yardstick.** Above it in every design at both readings; narrowly for lobules at the graders' fraction (smallest pairing {lo['graders']['min']:+.1f} against {lo['graders']['yardstick']:.1f}), whose superficial set is the unsteady one. "
      "**Both sources:** all four designs, and units in the form \"all\" as well.")
    w("- **What else differs.** Nothing that matters: the same 24 eyes, noise seeds and number of pictures; the `large` label is the same file in 19 to 23 of 24 eyes (the inner label also holds the few vessels of 19.8 um and more that lie in the deep slab) and marks the same share; "
      f"the pictures differ in what the question asks about, the slab, and with it in grey (mean grey of the training pictures {min(o['sets']['a']['grey_mean_train'] for o in q['Q1'].values()):.0f} to {max(o['sets']['a']['grey_mean_train'] for o in q['Q1'].values()):.0f} "
      f"against {min(o['sets']['b']['grey_mean_train'] for o in q['Q1'].values()):.0f} to {max(o['sets']['b']['grey_mean_train'] for o in q['Q1'].values()):.0f} of 255; the harness standardises every picture).")
    w(f"- **What the size is.** The report says it: most of the {q1['row']['mean']:+.1f} points is how much the networks mark on real images ({q1['marks_real_a']['mean']:.3f} against {q1['marks_real_b']['mean']:.3f}); with both marking equally much it is {q1['equal']['mean']:+.1f}. "
      "As a statement about which slab to train on for OCTA-500 it stands at any reading.")
    w("")

    # ---- Q2
    w("### 5.2 Q2, the pattern: stands (as \"nothing that can be put on a pattern\")")
    w("")
    for key, title in (("Q2_octa500_3m_inner", "OCTA-500, the inner sets"), ("Q2_rose1_svc_svc", "ROSE-1 superficial"), ("Q2_giarratano_svc", "Giarratano")):
        w(f"{title}:")
        w("")
        pair_table(list(q[key].values()))
    w("| design | `large` (inner set): label marks, training pictures | mean grey, inner / superficial pictures | `all`: label marks | `thick` or `thin`: label marks | networks mark on real images: OCTA-500 (inner) / ROSE-1 superficial / Giarratano |")
    w("|---|---|---|---|---|---|")
    for d in M.DESIGNS:
        w(f"| {d} | {E[f'r2_{d}_loss_inner']['large']['train']:.4f} | {E[f'r2_{d}_loss_inner']['grey_train']['mean']:.0f} / {E[f'r2_{d}_loss_svc']['grey_train']['mean']:.0f} | {E[f'r2_{d}_loss_svc']['all']['train']:.3f} | "
          f"{E[f'r2_{d}_loss_svc']['thick_thin']['train']:.3f} | {m(f'r2_{d}_loss_inner', O5, 'marks_real'):.3f} / {m(f'r2_{d}_loss_svc', 'rose1_svc', 'marks_real'):.3f} / {m(f'r2_{d}_loss_svc', 'giarratano', 'marks_real'):.3f} |")
    w("")
    bd = D["large_label_between_designs_dice"]
    sd_ = D["svc_labels_between_designs_dice"]
    w(f"- **OCTA-500.** The `large` label is the same vessels in all four designs (the same file in {min(v['eyes_identical'] for v in bd.values())} to {max(v['eyes_identical'] for v in bd.values())} of 24 eyes for any two designs, Dice {min(v['inner_loss'] for v in bd.values()):.3f} or more), so the designs differ by their pictures alone. "
      f"At the graders' fraction the four lie within {P * (max(gi.values()) - min(gi.values())):.1f} points and no pair is above its yardstick in every pairing. In the rows lobules stands under units by {ul['row']['mean']:.1f} ({ul['row']['min']:+.1f} to {ul['row']['max']:+.1f}), "
      f"which is real by the spread ({si['row']['sd_of_one_training']:.2f} for one training) and is the marked share ({m('r2_lobules_loss_inner', O5, 'marks_real'):.4f} against {m('r2_units_loss_inner', O5, 'marks_real'):.4f}): {ul['equal']['mean']:+.1f} with both marking equally much. The report says exactly this.")
    w(f"- **ROSE-1 superficial.** Within {P * (max(grose.values()) - min(grose.values())):.1f} points at the graders' fraction; {P * (max(orose.values()) - min(orose.values())):.1f} in the rows, with labels that differ between the designs (`thick` or `thin` marks {min(E[t]['thick_thin']['train'] for t in svc_loss):.3f} to {max(E[t]['thick_thin']['train'] for t in svc_loss):.3f} of a picture). "
      "One wording is not exact: the rows are not \"in the order of how little each design's label marks\" (units' label marks most and sprouts scores lowest); they are in the order of how little each design's networks mark on the real images, with units and sprouts level.")
    w(f"- **Giarratano.** Units and lobules above sprouts and fitted by {min(c['graders']['mean'] for c in cross):.1f} to {max(c['graders']['mean'] for c in cross):.1f} points at the graders' fraction, in every one of the 16 pairings, above the yardstick in each of the four pairs. "
      f"The labels part with the pictures: `all` marks {E['r2_units_loss_svc']['all']['train']:.3f} and {E['r2_lobules_loss_svc']['all']['train']:.3f} of a picture in units and lobules and {E['r2_sprouts_loss_svc']['all']['train']:.3f} and {E['r2_fitted_loss_svc']['all']['train']:.3f} in sprouts and fitted "
      f"(two designs' `all` labels of one eye overlap with a Dice of {min(v['all'] for v in sd_.values()):.2f} to {max(v['all'] for v in sd_.values()):.2f}: they hold different capillaries, as they must). The report's reading, a finding about the label before one about a pattern, is the most that follows.")
    w("- **Rating.** The answer is a negative one and follows from the tables; \"stands\". The report's own \"in sign only\" names the same thing from the other side: differences exist (lobules' rows on OCTA-500, the two pairs on Giarratano), none can be put on a pattern.")
    w("")

    # ---- Q3
    w("### 5.3 Q3, the form: stands in sign only")
    w("")
    rows = list(q["Q3_octa500_3m"].values()) + list(q["Q3_rose1_svc"].values()) + list(q["Q3_giarratano"].values()) + list(q["Q3_octa500_3m_svc"].values())
    pair_table(rows)
    lab = {}
    fl = D["svc_labels_of_the_two_forms"]
    for o in rows:
        d = o["a"].split("_")[1]
        if o["test"] == O5:
            x = D["large_label_of_the_two_forms"][f"{d}_{'inner' if o['a'].endswith('inner') else 'svc'}"]
            lab[f"{o['a']}|{o['b']}|{o['test']}"] = f"`large`: the same file in {x['labels_identical']} of {x['of']} pictures"
        elif o["test"] == "giarratano":
            lab[f"{o['a']}|{o['b']}|{o['test']}"] = f"`all`: no eye the same, Dice {fl[d]['all']['dice_mean_over_eyes']:.3f}"
        else:
            lab[f"{o['a']}|{o['b']}|{o['test']}"] = f"`thick` or `thin`: no eye the same, Dice {fl[d]['thick_or_thin']['dice_mean_over_eyes']:.3f} (the lines alone {fl[d]['thin']['dice_mean_over_eyes']:.2f})"
    else_table(rows, lab)
    su, ss_ = pr("Q3_octa500_3m", "r2_units_all_inner", "r2_units_loss_inner", O5), pr("Q3_octa500_3m", "r2_sprouts_all_inner", "r2_sprouts_loss_inner", O5)
    w(f"- **The sign.** \"All\" minus \"loss\" is positive in every pairing on every test once the two networks mark equally much ({q3o['equal']['mean']:+.1f} on OCTA-500, {q3r['equal']['mean']:+.1f} on ROSE-1 superficial, {q3g['equal']['mean']:+.1f} on Giarratano) and at the graders' fraction "
      f"({q3o['graders']['mean']:+.1f}, {q3r['graders']['mean']:+.1f}, {q3g['graders']['mean']:+.1f}), in both designs. \"On no test the worse form\" holds.")
    w(f"- **The size, against the yardstick.** OCTA-500: {rng(q3o, 'row')} in the rows, above the yardstick in both designs; at the graders' fraction {su['graders']['mean']:+.1f} for units (above its yardstick of {su['graders']['yardstick']:.1f}) and {ss_['graders']['mean']:+.1f} for sprouts "
      f"(smallest pairing {ss_['graders']['min']:+.1f}, yardstick {ss_['graders']['yardstick']:.1f}: not above). ROSE-1 superficial: nothing in the rows ({q3r['row']['min']:+.1f} to {q3r['row']['max']:+.1f}, the two designs with opposite signs), {rng(q3r, 'graders')} at the graders' fraction, above the yardstick in both designs. "
      f"Giarratano: {rng(q3g, 'row')} in the rows, above the yardstick; {rng(q3g, 'graders')} at the graders' fraction, above the yardstick and under a point.")
    w(f"- **The report's own rule.** \"Yes\" asks for the same sign in every pairing at the networks' own thresholds, the smallest pairing above a point and above the yardstick, and the sign kept at the graders' fraction. OCTA-500 and Giarratano meet it; ROSE-1 superficial does not "
      f"(rows {q3r['row']['min']:+.1f} to {q3r['row']['max']:+.1f}). Rated over the three tests the answer is \"in sign only\" by that rule.")
    w(f"- **What the rows of OCTA-500 measure.** The label is the same file in both forms; the pictures differ, and with them how much a network marks on real images: {q3o['marks_real_a']['mean']:.3f} against {q3o['marks_real_b']['mean']:.3f} (graders {m(inner_loss[0], O5, 'graders_mark'):.3f}). "
      f"Of the {q3o['row']['mean']:+.1f} points {q3o['equal']['mean']:+.1f} remain with both marking equally much. The gain is real as a row and is a gain of marking more; section 6 says why it cannot be handed on as a size.")
    w(f"- **What else differs, and the report does not say.** On Giarratano and on ROSE-1 superficial the LABEL changes with the form, because every rule marks what the form shows: the `all` labels of the two forms overlap with a Dice of {min(fl[d]['all']['dice_mean_over_eyes'] for d in ('units', 'sprouts')):.3f} "
      f"(they mark {fl['units']['all']['fraction_all_form']:.3f} against {fl['units']['all']['fraction_loss_form']:.3f} of a picture in units, {fl['sprouts']['all']['fraction_all_form']:.3f} against {fl['sprouts']['all']['fraction_loss_form']:.3f} in sprouts), `thick` or `thin` with "
      f"{min(fl[d]['thick_or_thin']['dice_mean_over_eyes'] for d in ('units', 'sprouts')):.2f} to {max(fl[d]['thick_or_thin']['dice_mean_over_eyes'] for d in ('units', 'sprouts')):.2f}, the thin lines alone with {min(fl[d]['thin']['dice_mean_over_eyes'] for d in ('units', 'sprouts')):.2f}. "
      "On those two tests \"the form\" is picture and label together, as the pattern is in Q2. Only on OCTA-500 is it the picture alone.")
    w("")

    # ---- Q4
    w("### 5.4 Q4, the label: stands")
    w("")
    rows = list(q["Q4"].values())
    pair_table(rows)
    l2 = D["large2_against_large"]
    lab = {f"{o['a']}|{o['b']}|{o['test']}": f"pictures: the same 96 files; labels: Dice {l2[o['a'].split('_')[1]]['dice_mean_over_eyes']:.2f}" for o in rows}
    else_table(rows, lab)
    w(f"- **Does the answer follow?** Yes: {rng(q4, 'row')} in the rows, {rng(q4, 'graders')} at the graders' fraction, {q4['equal']['mean']:+.1f} with both marking equally much, in all {q4['pairings']} pairings; many times the yardstick at every reading; the same in units and in sprouts. "
      f"On the ten validation eyes alone, which the rule's two numbers were not set on: {rng(q4, 'row_val')} and {rng(q4, 'graders_val')}.")
    w("- **What else differs.** Nothing in the pictures: the two sets of a design hold the same 96 files. The label is the whole difference: it marks a third more of a picture, and it changes two things at once, the cut (18.2 against 19.8 um) and the strokes (as wide as the vessel looks, against 2.3 px). Which of the two carries the gain was not separated; the report does not claim it was.")
    ask4 = sum(o["sets"]["a"]["label_fraction_train"] for o in rows) / len(rows)
    net4 = sum(o["sets"]["a"]["marks_real"] for o in rows) / len(rows)
    netb4 = sum(o["sets"]["b"]["marks_real"] for o in rows) / len(rows)
    gr4 = m(inner_loss[0], O5, "graders_mark")
    w(f"- **How much of it is asking for more.** The second label marks {l2['units']['fraction_large2_mean_over_eyes']:.3f} to {l2['sprouts']['fraction_large2_mean_over_eyes']:.3f} of a picture where the graders mark {m(inner_loss[0], O5, 'graders_mark'):.3f}; its networks then mark {q4['marks_real_a']['mean']:.3f} of a real image, the pilot's {q4['marks_real_b']['mean']:.3f}. "
      f"With the two networks of a pair marking equally much, {q4['equal']['mean']:+.1f} points remain; at the graders' fraction {q4['graders']['mean']:+.1f}. So {100 * q4['equal']['mean'] / q4['row']['mean']:.0f} % of the {q4['row']['mean']:+.1f} is WHICH pixels are marked (wide vessels drawn wide, and the vessels between the two cuts); "
      f"the rest is HOW MANY: a label that asks on its training pictures for {100 * (ask4 / gr4 - 1):.0f} % more than the graders mark meets a network that marks {100 * (1 - net4 / ask4):.0f} % less on real pictures than its label asks, "
      f"and the network ends {100 * (1 - net4 / gr4):.0f} % under the graders' amount where the pilot's label leaves it {100 * (1 - netb4 / gr4):.0f} % under.")
    w("- **Home ground.** Section 4.3. The rule was set on the labels of 140 of the 150 images scored, by two numbers and a form chosen on them; the ten other eyes agree. That makes the gain a gain of knowing how THESE graders label, which is what a label rule is for and what the test part, labelled by the same graders, would reward as well; it says nothing about another data set's graders.")
    w("")

    # ---- Q5
    w("### 5.5 Q5, the renderer: stands in sign only")
    w("")
    rows = list(q["Q5"].values())
    pair_table(rows)
    else_table([o for o in rows if o["test"] == O5 and "export" in o["b"]], {})
    w("- The report's three statements follow from its tables, and it rates them \"in sign only\" itself. (a) The lift of round 1 units on OCTA-500 is the inner slab: against the pilot's sets the inner sets are ahead in every pairing at every reading, above the yardstick. That is Q1's effect seen from the pilot's side, "
      "not a property of the renderer's chain. (b) The deep row: section 5.6. (c) Superficial against superficial there is no common sign over tests and readings: no gain is shown.")
    w("- **What else differs** is most of it, as the report says: 24 other eyes, 87 pictures against 116, a `large` label that marks 0.062 against 0.058 of a training picture, and on ROSE-1 superficial and Giarratano other label policies. Nothing here is the renderer alone.")
    w("")

    # ---- Q6
    w("### 5.6 Q6, the deep slab: stands as a reading of four single trainings")
    w("")
    w("| set | cl-F1@3 at its threshold (0.95, the end of the grid) | on the validation part | best threshold tried beyond the grid | at the fraction of the graders' grown lines | share of its marks in the labelled zone: by the report's formula / exactly | marks of a real image (graders' grown lines) | its grown label marks, training / validation pictures | the network marks there |")
    w("|---|---|---|---|---|---|---|---|---|")
    for d in M.DESIGNS:
        x = dv[d]
        w(f"| `r2_{d}_loss_dvc` | {x['own']:.3f} | {x['own_val']:.3f} | {x['best_tried']:.3f} at {x['best_tried_threshold']} | {x['graders']:.3f} at {x['graders_threshold']:.4f} | {x['share_in_zone_colleagues_formula']:.3f} / {x['share_in_zone_exact']:.3f} | "
          f"{x['marks_real']:.3f} ({x['graders_mark']:.3f}) | {x['label_train']:.3f} / {x['label_own']:.3f} | {x['marks_train']:.3f} / {x['marks_own']:.3f} |")
    w("")
    w(f"- **The numbers** of the report's deep tables are mine (section 1). The four records are made again from their weights to the last digit, with thresholds chosen again at 0.95.")
    w(f"- **What can be read**, as the report says: these four networks put {min(x['share_in_zone_exact'] for x in dv.values()):.2f} to {max(x['share_in_zone_exact'] for x in dv.values()):.2f} of their marks into the zone in which the graders traced ({dv['units']['zone_fraction']:.3f} of an image), where the pilot's two networks put "
      f"{pe['share_in_zone_colleagues_formula']:.2f} and {pp_['share_in_zone_colleagues_formula']:.2f} and the null set's {dn['share_in_zone_colleagues_formula']:.2f}. Four of four single trainings of four designs do it, which is some repetition; none is a second training of the same set.")
    w(f"- **What cannot be read**, as the report says: an order of the designs (one training each, no yardstick; the order turns between 0.95 and the best threshold); a row inside the grid (beyond 0.95 the score rises by {P * min(x['best_tried'] - x['own'] for x in dv.values()):.1f} to {P * max(x['best_tried'] - x['own'] for x in dv.values()):.1f} points); "
      "how a deep bed looks; a win over the filter as a segmentation.")
    w(f"- **Two wordings.** \"At about the graders' amount\": the networks mark {min(x['marks_real'] for x in dv.values()):.3f} to {max(x['marks_real'] for x in dv.values()):.3f} of an image where the graders' grown lines mark {dv['units']['graders_mark']:.3f}, "
      f"that is {min(x['marks_real'] for x in dv.values()) / dv['units']['graders_mark']:.1f} to {max(x['marks_real'] for x in dv.values()) / dv['units']['graders_mark']:.1f} times as much. And the share of the marks in the zone is computed in the report from two fractions with different denominators (the zone's over all pixels, the marks' over the valid ones), "
      "which makes every share 0.5 % too small; the table gives both. Neither changes a reading.")
    w("- **Rating.** The report's \"yes\" here rates a reading, not an effect; as a reading it stands. The validation part is no cleaner than the rest for these rows (section 6, point 4).")
    w("")

    # ------------------------------------------------------------------ 6. not carried
    w("## 6. What the report claims and the evidence does not carry (task 6)")
    w("")
    r2u, r2s = m(large2[0], O5, "own") - m("r2_units_loss_svc", O5, "own"), m(large2[1], O5, "own") - m("r2_sprouts_loss_svc", O5, "own")
    q1u, q1s = pr("Q1", "r2_units_loss_inner", "r2_units_loss_svc", O5), pr("Q1", "r2_sprouts_loss_inner", "r2_sprouts_loss_svc", O5)
    q4u, q4s = pr("Q4", large2[0], "r2_units_loss_inner", O5), pr("Q4", large2[1], "r2_sprouts_loss_inner", O5)
    w(f"1. **The sizes handed on \"for the next training sets\"** (In short, points 3 and 4; the verdict of the summary): \"the second label rule (+9.6 in the rows of OCTA-500), the slab of both (+11.8) and every capillary in place of the stand-in loss (+4.2). No set has all three; ... whether the three add up is not known.\" "
      "The sentence is careful, and the report's own tables say more than \"not known\".")
    w(f"   - Two of the three are already together in the two best sets: the sets of the second rule are inner sets. From the superficial set of the same design with the pilot's label to them it is {P * r2u:+.1f} (units) and {P * r2s:+.1f} points (sprouts) in the rows: "
      f"the slab's step under the pilot's label ({q1u['row']['mean']:+.1f} and {q1s['row']['mean']:+.1f}) and the label's step on the inner pictures ({q4u['row']['mean']:+.1f} and {q4s['row']['mean']:+.1f}). "
      "That two steps sum to the whole is arithmetic, not a finding: the fourth corner, the second label on superficial pictures, was not trained, so the test does not say whether the label's step is the same on both slabs. "
      f"What it does say is that {q4['row']['mean']:+.1f} and {q1['row']['mean']:+.1f} are not gains still to be had over the rows of {lohi(large2, O5, 'own')}: those rows hold both. Of the three only the form is still to be had there.")
    w("   - The form cannot be expected to add its size there. A network's row cannot lie above its Dice at its best single threshold:")
    w("")
    w("   | set (means of two trainings, OCTA-500) | marks on real images (graders 0.065) | Dice at its own threshold | at its best single threshold | room left to a better operating point, points |")
    w("   |---|---|---|---|---|")
    for t in ["r2_units_loss_svc", "r2_units_loss_inner", "r2_units_all_inner", "r2_units_loss_inner_large2", "r2_sprouts_loss_svc", "r2_sprouts_loss_inner", "r2_sprouts_all_inner", "r2_sprouts_loss_inner_large2", "kreitnerstroke"]:
        w(f"   | `{t}`{' (the earlier simulator, stroke labels)' if t == 'kreitnerstroke' else ''} | {m(t, O5, 'marks_real'):.3f} | {m(t, O5, 'own'):.3f} | {m(t, O5, 'best'):.3f} | {m(t, O5, 'room_own_to_best'):.1f} |")
    w("")
    w(f"     The form's {q3o['row']['mean']:+.1f} points were earned by marking more ({q3o['equal']['mean']:+.1f} at equal marked fractions). A set with the second label stands {m(large2[1], O5, 'room_own_to_best'):.1f} and {m(large2[0], O5, 'room_own_to_best'):.1f} points under its best single threshold; "
      f"under the pilot's label the form lifts the best single threshold by {P * (m(all_inner[0], O5, 'best') - m(inner_loss[0], O5, 'best')):.1f} (units) and {P * (m(all_inner[1], O5, 'best') - m('r2_sprouts_loss_inner', O5, 'best')):.1f} points (sprouts). "
      f"If it does the same under the second label, a set with all three stands {env['form_room'][0]:.1f} to {env['form_room'][1]:.1f} points above the two best sets at the most, not {q3o['row']['mean']:.1f}. "
      "That set was not trained: this is what the test's own numbers let one expect, not a measurement. What the three effects share is one currency, the marked share on real images; each buys part of the same gap, and the gap is nearly closed in the two best sets.")
    w(f"2. **\"Carried by the evidence: yes\" for the form** (Q3). By the report's own rule it is \"yes\" on OCTA-500 and Giarratano and not on ROSE-1 superficial; at the graders' fraction on OCTA-500 it is {q3o['graders']['mean']:+.1f} with a yardstick of {q3o['graders']['yardstick']:.1f}; and on ROSE-1 superficial and Giarratano the label changes with the form, which the report states for the pattern (Q2) and not for the form (section 5.3). "
      "\"Every capillary is the better or the level form at equal marking, on every test and in both designs\" is what stands.")
    il, l2t = ["r2_units_loss_inner", "r2_sprouts_loss_inner"], large2
    w("3. **\"On their own pictures\" as the measure of what carries over** (Q1: \"19 % less on real images than on their own pictures\"; Q4: \"16 % less ..., as those of the pilot's label do (18 %)\", from which: \"what the rule changes is what is asked of the network, not what carries over to real pictures\"). "
      "The own pictures are the 9 validation pictures of two eyes, and those two eyes carry less label than the 22 that are trained on:")
    w("")
    w("   | sets (means) | label marks: 87 training pictures | 9 validation pictures | networks mark: training pictures | validation pictures | real images | graders | real against validation pictures | real against the training label | real against the graders |")
    w("   |---|---|---|---|---|---|---|---|---|---|")
    for name, tags in (("the four inner sets, form \"loss\", pilot's label", inner_loss), ("the two inner sets, form \"all\", pilot's label", all_inner), ("the two sets of the second label", large2), ("the four superficial sets on OCTA-500, pilot's label", svc_loss)):
        g = lambda k: mean([m(t, O5, k) for t in tags])  # noqa: E731
        w(f"   | {name} | {g('label_train'):.3f} | {g('label_val'):.3f} | {g('marks_train'):.3f} | {g('marks_val'):.3f} | {g('marks_real'):.3f} | {g('graders_mark'):.3f} | {P * (g('marks_real') / g('marks_val') - 1):+.0f} % | {P * (g('marks_real') / g('label_train') - 1):+.0f} % | {P * (g('marks_real') / g('graders_mark') - 1):+.0f} % |")
    w("")
    g = lambda tags, k: mean([m(t, O5, k) for t in tags])  # noqa: E731
    w(f"     The percentages of the report are right as computed, and they are percentages against two sparse eyes. Against what the label asks on the pictures a network is trained on, the networks of the pilot's label mark {P * (1 - g(il, 'marks_real') / g(il, 'label_train')):.0f} % less on real images and those of the second label "
      f"{P * (1 - g(l2t, 'marks_real') / g(l2t, 'label_train')):.0f} % less: the report's conclusion (the same shortfall under both labels) holds on that footing too, with a shortfall of a third, not a sixth. And it has a second side that the sentence leaves out: measured against the graders, the networks of the second label are {P * (1 - g(l2t, 'marks_real') / g(l2t, 'graders_mark')):.0f} % short and those of the pilot's "
      f"{P * (1 - g(il, 'marks_real') / g(il, 'graders_mark')):.0f} %. The rule closes most of the gap to the graders' amount by asking for more than the graders mark.")
    w("4. **The validation part as the clean part.** The report reads every set against the filter \"on the validation part, where its parameters were not searched\". That is right of the filter. Of the sets it holds for OCTA-500 only (the second rule did not see eyes 10441 to 10450). "
      "The renderer's AngioVue numbers, the number of the stand-in loss among them, were fitted on statistics of all 30 scans of the ROSE-1 training folders (`render/real_reference.py`; its maker's account), which are the training AND the validation part of the split; and the stroke of the renderer's `all` label was set on Giarratano regions 1 to 30, again both parts (README of the sets). "
      "So for ROSE-1 and Giarratano a set's score on the validation part is no cleaner than on the rest. The report says that ROSE-1 rows are rows of a renderer fitted to ROSE-1; it does not say that this takes the validation part with it. No bar is crossed on either test, so no conclusion hangs on it.")
    w(f"5. **\"The first simulated sets of this project above the best filter and above both rows of the earlier simulator in Dice.\"** True of the rows ({lohi(large2, O5, 'own')} against {flt[O5]['whole']:.3f}, {m('kreitner', O5, 'own'):.3f} and {m('kreitnerstroke', O5, 'own'):.3f}), and the report adds the two limits itself (clDice; the earlier simulator's pictures never had this rule). "
      f"Two things belong beside it when it is quoted. Under ONE label rule, the pilot's, the earlier simulator's pictures are ahead of every round 2 picture set in the rows ({m('kreitnerstroke', O5, 'own'):.3f} against {min(m(t, O5, 'own') for t in inner_loss + all_inner):.3f} to {max(m(t, O5, 'own') for t in inner_loss + all_inner):.3f}) "
      f"and level with the best of them at the graders' fraction ({m('kreitnerstroke', O5, 'graders'):.3f} against {min(m(t, O5, 'graders') for t in inner_loss + all_inner):.3f} to {max(m(t, O5, 'graders') for t in inner_loss + all_inner):.3f}): what round 2 has shown above the earlier simulator is a label rule fitted to the OCTA-500 graders, not yet pictures. "
      "And the rule's two numbers come from real labels of the set that is scored (section 4.3): \"trained on simulated pictures alone\" is true of the pictures and of every training; the label rule was read off 140 real labels.")
    w("6. **Smaller wordings.** (a) ROSE-1 superficial, Q2: \"in the order of how little each design's label marks\" (section 5.2). (b) Q6: \"at about the graders' amount\" for 1.1 to 1.7 times (section 5.6). "
      "(c) Q1: \"Trainings of this question with a record: 12 of 12\" beside an answer that rests on 16 trainings (the count is the queue's bookkeeping, which books four of them under Q2). "
      "(d) The deep table's cell for the pilot's thin-volume network \"at the fraction of the graders' grown lines\" is printed with 0.001 marked: it is not at that fraction, and no threshold is (section 1). "
      f"(e) Q6: \"inside it a tolerance of 3 px separates little: the null set's network has 0.866 there\": 0.866 is that network's centre-line F1 inside the zone; its precision inside the zone, which the sentence and the bullet above it are about, is {dn['zone_cl_precision']:.3f}, as the bullet has it.")
    w("")
    w("What the report could have claimed and did not: that every round 2 record is reproducible to the last digit from its weights when the network is put into the memory format of the harness (it reports 2e-04).")
    w("")

    # ------------------------------------------------------------------ 7. corrections
    w("## 7. Corrections before the report is quoted")
    w("")
    w("In order of weight. None changes a number of a table.")
    w("")
    w(f"1. In short, points 3 and 4, and the verdict of the summary: do not hand the three sizes on as gains to be had together. Say that the two sets of the second rule already hold the slab of both and the second label ({P * r2u:+.1f} and {P * r2s:+.1f} points over the superficial sets with the pilot's label), "
      f"so that of the three only the form is still to be had over them, and that with the second label a network stands {m(large2[1], O5, 'room_own_to_best'):.1f} to {m(large2[0], O5, 'room_own_to_best'):.1f} points under its best single threshold: "
      f"by the test's own numbers the form has {env['form_room'][0]:.1f} to {env['form_room'][1]:.1f} points to add there at the most, not {q3o['row']['mean']:.1f}. \"Every capillary\" remains the form to render; its {q3o['row']['mean']:+.1f} is not a forecast.")
    w("2. Q3: \"in sign only\" by the report's own rule; add that on ROSE-1 superficial and Giarratano the label changes with the form.")
    w("3. Q1 and Q4: where \"on their own pictures\" is the yardstick of what carries over, say that these are two eyes whose labels mark a fifth less than the training labels, and give the shortfall against the training label (a third, under both labels) and against the graders (a third with the pilot's label, an eighth with the second).")
    w("4. Beside \"above the best filter and above the earlier simulator\": the earlier simulator's pictures under the pilot's rule against round 2's pictures under the same rule (point 5 of section 6).")
    w("5. \"What is weak\", point 6: the ROSE-1 fit of the renderer took all 30 scans of the training folders, so the validation part of ROSE-1 is not clean for these sets; the same for Giarratano and the stroke of `all`.")
    w("6. The wordings of section 6, point 6.")
    w("")
    w("For the coordinator, not for the report: `eval/protocol.md` now carries round 2 sets in its list of spreads (written by the harness's own `fill_protocol.py`); `round2/judging/render/octa_render.py` is version 2 by now, and the file the sets were made with is `round3/render_v1/octa_render.py`; "
      "at the top of `restricted/_sheets/` lies `rose1_test_01_05_08.png` of 2 December 19:28, by its name a picture of three ROSE-1 TEST images, older than the harness's folder (not opened by me, not of this test); "
      "and since 22:02 another session runs development trainings of sets of its own with the same harness (records `dev__sim__g1*` in `eval/runs_dev/`): they are not of this test; every one of them rewrites `eval/results_dev.json` and `eval/results_dev.md`. Whether the harness's protocol check still passes with them I did not test (that check reads the test parts).")
    w("")

    # ------------------------------------------------------------------ 8. limits
    w("## 8. Limits of this verification")
    w("")
    w(f"- {len(v3)} of the 54 trainings {'was' if len(v3) == 1 else 'were'} made again. That the others are what their sets give rests on the same code, the same command, and on weights that give their records to the last digit.")
    w("- No further seed was trained. Where section 5 says \"in sign only\", the size stays open.")
    w("- The readings at the graders' fraction, at equal marked fractions and at the best single threshold are diagnoses, the colleague's and mine; they take rows apart and are not rows. \"At the graders' fraction\" uses the mean labelled fraction of the real images, \"best single threshold\" their labels.")
    w("- The sets: the label POLICIES were not made again from the networks (that `thick`, `thin`, the ring and the second label hold the vessels their rules name); what was checked is that the labels lie on their pictures, what they mark, what is the same between sets, the split, and for two eyes of 96 that network, pictures and the renderer's own label come out again. "
      "The second rule's two numbers were made again from the set maker's stored profiles, not from the real pictures. The set maker's comparison of the pictures with real ones (his section 6) was not made again.")
    w("- The harness itself was not verified again (its own check and the earlier verification stand for it); that my scores, written independently, give its records to the last digit for 54 records is a check of its scoring on this data.")
    w("- No sheet was looked at: nothing here rests on a picture. The sentences of the report that describe its sheets are one AI model's reading, as it says.")
    w("- No test part was read by any script, so nothing here says how a set would score there. One slip at the keyboard: when I looked up the FORMAT of the real files (22:20, a few lines typed into the interpreter, not a script), the listing went over the three folders of the OCTA-500 copy, `test` among them, "
      "and asked each file for its mode, size and data type. No pixel value was looked at, printed, kept or used.")
    w("- Unverified, and passed on as such where used: the renderer's maker's account of what its device numbers were fitted on (I read the line of his script and his summary, I did not run the fit), the continuity and twigs experiments, the anatomy judging.")
    w("")
    return write_last(W, env)


def write_last(W: list, env: dict) -> None:
    w = W.append
    v3 = env["v3"]
    V = L.V
    du = subprocess.run(["du", "-sm", str(V)], capture_output=True, text=True).stdout.split()[0]
    parts = {p: subprocess.run(["du", "-sm", str(V / p)], capture_output=True, text=True).stdout.split()[0] for p in ("out", "shadow", "work", "logs") if (V / p).exists()}
    free = subprocess.run(["df", "-BG", "--output=avail", str(V)], capture_output=True, text=True).stdout.split()[-1]
    w("## 9. Scripts, compute, what was changed")
    w("")
    w("| script (`transfer/verify/`) | what it does | output (`transfer/verify/out/`) |")
    w("|---|---|---|")
    w("| `mylib.py` | own readers (development parts only), the network from its weights file, own scores | |")
    w("| `v2_records_audit.py` | every record by its statements and by the files; test mode, few labels, weights, job logs | `v2_audit.json` |")
    w("| `make_shadow.sh`, `retrain.py`, `v3_compare_retrained.py` | trainings from scratch in a shadow root; records and weights compared | `v3_retrained.json`; `verify/shadow/` |")
    w("| `v4_rescore.py` | all 82 networks applied again: thresholds, every score of every image, readings, histograms of the outputs | `v4/` |")
    w("| `model.py`, `v1_tables.py`, `v7_summary.py` | my own readings, pairs and yardsticks; every table of the report and the 29 rows of the summary against them | `v1_tables.json`, `v7_summary.json` |")
    w("| `v8_wrong.py` | the table of what the networks get wrong, by my own code | `v8_wrong.json` |")
    w("| `v5_sets.py`, `v5c_slabs.py` | the sets on disk: split, validation eyes, registration, what is the same between sets, the second rule; two eyes grown, built and rendered again, and the slabs by the networks' own beds | `v5_sets.json`, `v5c_slabs__*.json` |")
    w("| `v6_effects.py` | every question's pairs by every reading, the spread between trainings, what each network marks where | `v6_effects.json` |")
    w("| `v9_write_report.py`, `v9_part2.py` | this file; the sentences of the report's answers against my numbers | `transfer/verify.md`, `v9_sentences.json` |")
    w("| `chain.sh`, `chain2.sh` | the order in which the above ran, one process after the other | `logs/chain.log` |")
    w("| `v10_state_after.py` | what has changed since the checksums of 22:17 in the folders that were read | `state_after.txt`, `state_after.json` |")
    w("")
    tr = "; ".join(f"`{r['set']}` seed {r['seed']}: {r['job']['wall_s']:.0f} s wall, {r['job']['cpu_user_s'] + r['job']['cpu_sys_s']:.0f} s CPU, {r['job']['peak_rss_mb']:.0f} MB" for r in v3 if r.get("job"))
    beside = env["beside"]
    w(f"- **Trainings:** {len(v3)}, " + ("never beside another process that had PyTorch loaded" if not beside else "the first never beside another process that had PyTorch loaded, the second for its first 5 seconds beside a training of another session that began in the same second and gave way (section 3)")
      + f" ({tr}). Everything else was inference and arithmetic, one process at a time at `nice -n 5`, one thread: the reading of the 82 networks took 29 minutes, the two eyes 3, the rest under 15 together. "
      "The load average stood between about 4 and 7 throughout (other sessions' work); I did not wait for it, as the coordinator's note says, and changed nothing of the scheduling. No process of mine was built to hold more than about 1 GB (the trainings, measured: under 0.7 GB).")
    w(f"- **Weights:** the {len(v3)} of the shadow root (`verify/shadow/eval/weights/`, networks that saw simulated pictures only). No network of this verification saw a real label in training, none a ROSE image or label. No picture was written by any script of mine, so none shows ROSE; "
      "the outputs hold numbers per image and histograms of network outputs without positions. Nothing was put under `restricted/`.")
    sa = env["sa"]
    hr = sa["harness_records"]
    others = ", ".join("`" + x["path"] + "`" for x in hr["changed"] + hr["new"])
    by_time = sa["files_written_since_i_began"]["folders"]
    w("- **Changed by me:** nothing outside `transfer/verify/` and this file. My scripts write under `transfer/verify/` only; the trainings wrote into the shadow root, whose `eval/` is a folder of its own (only the data, the restricted data, `research/` and the harness's code are links there, and they were read). "
      f"By checksum (lists of 22:17 in `verify/out/state_before/`, compared again at {sa['compared_at_utc'].split()[3][:5]}: `verify/out/state_after.txt`, `v10_state_after.py`): the harness's code {sa['harness_code']['same']} of {sa['harness_code']['listed']} files the same bytes, "
      f"the 26 sets with their code {sa['sets']['same']:,} of {sa['sets']['listed']:,}, the colleague's files under `transfer/` {sa['transfer']['same']} of {sa['transfer']['listed']}, the renderer's top folder {sa['render']['same']} of {sa['render']['listed']}, "
      f"the harness's records, weights and tables {hr['same']} of {hr['listed']}. "
      + (f"What differs there is another session's, not mine: {others} (its development trainings of sets of its own rewrote the development table and added records and weights; no record or weight of round 2 or of the bar changed). " if hr["changed"] or hr["new"] else "")
      + f"By the time of the files: none under {', '.join('`' + k.replace('../', '') + '`' for k in by_time)} has been written since I began at 22:13 ({sum(max(v, 0) for v in by_time.values())} files), my own folder apart. "
      "The repository is named by no script of mine. The two networks built for section 4.4 were deleted when their eyes were done, the two eyes grown for them before this file was written.")
    w(f"- **Disk:** `transfer/verify/` holds {du} MB ({', '.join(f'{k} {v} MB' for k, v in parts.items())}); {free} free on the disk when this was written.")
    w("")
