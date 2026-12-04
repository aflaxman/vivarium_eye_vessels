"""The numbers that stand in the SENTENCES of pilot/results.md (not in its tables), made again.

    python -I v7_prose.py

For each sentence fragment below, the numbers are computed from the run records (functions of
v1_tables_from_records.py), from my own application of the weights (out/v4/) or from my own application of the
reverse-test networks (out/v5/), written into the fragment in the report's own wording, and the fragment is looked
up in the report (white space aside). A fragment that is not found is printed with what I compute, to be read
against the report by hand: the cause is then a number that differs, or wording I did not match.
Output: out/v7_prose.json.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("v1", HERE / "v1_tables_from_records.py")
v1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v1)
OUT = v1.OUT
SVC6 = v1.SVC6
CAP4 = ["units_export_svc", "units_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]


def f3(x: float) -> str:
    return f"{x:.3f}"


def f2(x: float) -> str:
    return f"{x:.2f}"


def pt(x: float) -> str:
    return f"{100 * x:.1f}"


def pc(x: float) -> str:
    return f"{100 * x:.0f}"


def pc1(x: float) -> str:
    return f"{100 * x:.1f}"


def rng(vals, f=pt) -> str:
    return f"{f(min(vals))} to {f(max(vals))}"


def main() -> int:
    text = re.sub(r"\s+", " ", (v1.OCTA / "pilot" / "results.md").read_text())
    checks = []

    def say(where: str, fragment: str) -> None:
        checks.append({"where": where, "fragment": fragment, "found": re.sub(r"\s+", " ", fragment) in text})

    R = {(n, t): v1.sim_records(f"pilot_{n}", t) for t, ns in v1.SETS_OF.items() for n in ns}
    mean = lambda n, t, key=None, part="all": float(np.mean([v1.mean_on(r, key or v1.PRIMARY[t], part) for r in R[(n, t)].values()]))  # noqa: E731
    bar = {t: {"filter": v1.best_filter(t), "null": v1.sim_records("nullcurves", t), "earlier": v1.sim_records("kreitner", t)} for t in v1.PRIMARY}
    bmean = lambda t, k, part="all": float(np.mean([v1.mean_on(r, v1.PRIMARY[t], part) for r in bar[t][k].values()]))  # noqa: E731
    fmean = lambda t, part="all": v1.mean_on(bar[t]["filter"], v1.PRIMARY[t], part)  # noqa: E731
    stroke = v1.mean_on(v1.sim_records("kreitnerstroke", "octa500_3m")[0], "dice")

    o, r_, g, d = "octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"
    say("3.1 null", f"Above the null set: every set, by {rng([mean(n, o) - bmean(o, 'null') for n in SVC6])} points")
    say("3.1 earlier", f"Below the earlier simulator: every set, by {rng([bmean(o, 'earlier') - mean(n, o) for n in SVC6])} points; and by {rng([stroke - mean(n, o) for n in SVC6])} points below")
    say("3.1 filter", f"Below the best filter: every set, by {rng([fmean(o) - mean(n, o) for n in SVC6])} points on the whole development part and "
                      f"{rng([fmean(o, 'val') - mean(n, o, part='val') for n in SVC6])} on the validation part")
    say("3.1 precise", f"cl-prec@3 {rng([mean(n, o, 'cl_precision') for n in SVC6], f3)}, cl-rec@3 {rng([mean(n, o, 'cl_recall') for n in SVC6], f3)}; they mark "
                       f"{rng([mean(n, o, 'pred_fraction') for n in SVC6], f3)} of the pixels")
    say("3.2 null", f"Above the null set: every set, by {rng([mean(n, r_) - bmean(r_, 'null') for n in SVC6])} points, on all 30 images")
    say("3.2 quick null", f"about {rng([mean(n, r_) - 0.606 for n in SVC6])} points remain")
    say("3.2 earlier", f"Around the earlier simulator: from {100 * min(mean(n, r_) - bmean(r_, 'earlier') for n in SVC6):+.1f} to {100 * max(mean(n, r_) - bmean(r_, 'earlier') for n in SVC6):+.1f} points")
    say("3.2 filter", f"Below the best filter: every set, by {rng([fmean(r_) - mean(n, r_) for n in SVC6])} points on the whole development part and "
                      f"{rng([fmean(r_, 'val') - mean(n, r_, part='val') for n in SVC6])} on the validation part")
    say("3.2 centre lines", f"({rng([mean(n, r_, 'cl_f1') for n in SVC6], f3)} against {f3(float(np.mean([v1.mean_on(x, 'cl_f1') for x in bar[r_]['earlier'].values()])))} and "
                            f"{f3(v1.mean_on(bar[r_]['filter'], 'cl_f1'))})")
    say("3.2 recall", f"(cl-rec@3 {rng([mean(n, r_, 'cl_recall') for n in SVC6], f3)})")
    say("3.3 units", f"{pt(fmean(g) - mean('units_export_svc', g))} points below the filter ({pt(fmean(g, 'val') - mean('units_export_svc', g, part='val'))} on the validation part)")
    say("3.3 trees", f"{pt(mean('units_export_svc', g) - mean('trees_export_svc', g))} points below the set with capillaries and {pt(bmean(g, 'null') - mean('trees_export_svc', g))} below the null set")
    say("3.4 export", f"It is {pt(fmean(d) - mean('units_export_dvc', d))} points below the filter and {pt(mean('units_export_dvc', d) - bmean(d, 'null'))} above the null set")
    da = v1.diff(v1.per_image(R[('units_physics_dvc', d)][0], 'cl_f1'), v1.per_image(R[('units_export_dvc', d)][0], 'cl_f1'), v1.part_ids(bar[d]['filter'], 'all'))
    say("3.4 instrument", f"by {pt(da['mean'])} points, on {da['better']} of the 30 images")
    lf = {p: float(np.mean([x["label_fraction"] for x in R[("units_export_svc", g)][0]["per_image"] if x["sid"] in v1.part_ids(bar[g]["filter"], p)])) for p in ("train", "val")}
    say("2 home ground", f"The Giarratano labels mark {f3(lf['train'])} of the training part and {f3(lf['val'])} of the validation part")
    sp = lambda n, t: [v1.mean_on(x, v1.PRIMARY[t]) for x in R[(n, t)].values()]  # noqa: E731
    spb = lambda k, t: [v1.mean_on(x, v1.PRIMARY[t]) for x in bar[t][k].values()]  # noqa: E731
    say("4 units", f"are {pt(np.ptp(sp('units_export_svc', o)))} points apart on OCTA-500 and {pt(np.ptp(sp('units_export_svc', r_)))} on ROSE-1 superficial: as close as the trainings on the "
                   f"earlier simulator's set ({pt(np.ptp(spb('earlier', o)))} and {pt(np.ptp(spb('earlier', r_)))})")
    say("4 trees", f"are {pt(np.ptp(sp('trees_export_svc', o)))} points apart on OCTA-500 and {pt(np.ptp(sp('trees_export_svc', r_)))} on ROSE-1 superficial; the trainings on the null set, "
                   f"the least steady row of the bar, are {pt(np.ptp(spb('null', o)))} and {pt(np.ptp(spb('null', r_)))} points apart")
    pair = lambda a, b, t, s: v1.diff(v1.per_image(R[(a, t)][s], v1.PRIMARY[t]), v1.per_image(R[(b, t)][s], v1.PRIMARY[t]), v1.part_ids(bar[t]["filter"], "all"))  # noqa: E731
    c0, c1 = pair("units_export_svc", "trees_export_svc", o, 0), pair("units_export_svc", "trees_export_svc", o, 1)
    q0, q1 = pair("units_export_svc", "trees_export_svc", r_, 0), pair("units_export_svc", "trees_export_svc", r_, 1)
    say("5.1 picture plane OCTA", f"+{pt(c0['mean'])} points with seed 0 and +{pt(c1['mean'])} with seed 1 (mean +{pt((c0['mean'] + c1['mean']) / 2)}; the set with capillaries is better on "
                                  f"{c0['better']} of 150 and {c1['better']} of 150 eyes)")
    say("5.1 picture plane ROSE", f"+{pt(q0['mean'])} and +{pt(q1['mean'])} (mean +{pt((q0['mean'] + q1['mean']) / 2)}; better on {q0['better']} of 30 and {q1['better']} of 30 images)")
    say("5.1 size", f"the two seeds give {pt(abs(c1['mean'] - c0['mean']))} points apart on OCTA-500 and {pt(abs(q1['mean'] - q0['mean']))} on ROSE-1")
    u_o, u_r = pair("units_physics_svc", "trees_physics_svc", o, 0), pair("units_physics_svc", "trees_physics_svc", r_, 0)
    m_o, m_r = pair("mesh_physics_svc", "trees_physics_svc", o, 0), pair("mesh_physics_svc", "trees_physics_svc", r_, 0)
    say("5.1 thin volume units", f"units_physics_svc minus trees_physics_svc: {100 * u_o['mean']:+.1f} points on OCTA-500 and {100 * u_r['mean']:+.1f} on ROSE-1 superficial")
    say("5.1 thin volume mesh", f"{100 * m_o['mean']:+.1f} (better on {m_o['better']} of 150 eyes) and {100 * m_r['mean']:+.1f} (better on {m_r['better']} of 30 images)")
    t_o, t_r = pair("mesh_physics_svc", "meshnotwigs_physics_svc", o, 0), pair("mesh_physics_svc", "meshnotwigs_physics_svc", r_, 0)
    say("5.2 twigs", f"OCTA-500: {100 * t_o['mean']:+.1f} points for the set with twigs (better on {t_o['better']} of 150 eyes")
    say("5.2 twigs ROSE", f"ROSE-1 superficial: {100 * t_r['mean']:+.1f} (better on {t_r['better']} of 30 images)")
    e_o, e_r = pair("units_physics_svc", "mesh_physics_svc", o, 0), pair("units_physics_svc", "mesh_physics_svc", r_, 0)
    say("5.3 design", f"units_physics_svc minus mesh_physics_svc: {100 * e_o['mean']:+.1f} points on OCTA-500 (better on {e_o['better']} of 150 eyes) and {100 * e_r['mean']:+.1f} on ROSE-1 superficial "
                      f"(better on {e_r['better']} of 30 images)")
    i_o, j_o = pair("units_export_svc", "units_physics_svc", o, 0), pair("trees_export_svc", "trees_physics_svc", o, 0)
    i_r, j_r = pair("units_export_svc", "units_physics_svc", r_, 0), pair("trees_export_svc", "trees_physics_svc", r_, 0)
    say("5.4 instrument OCTA", f"units_export_svc minus units_physics_svc {100 * i_o['mean']:+.1f} points; trees_export_svc minus trees_physics_svc {100 * j_o['mean']:+.1f}")
    say("5.4 instrument ROSE", f"units {100 * i_r['mean']:+.1f} points (better on {i_r['better']} of 30 of 30 images), trees {100 * j_r['mean']:+.1f}".replace(" of 30 of 30", " of 30"))

    # ---- from my own application of the weights
    v4 = {}
    for p in sorted((OUT / "v4").glob("dev__sim__*.json")):
        x = json.loads(p.read_text())
        v4[(x["tag"].removeprefix("pilot_"), x["test"], x["seed"])] = x
    if v4:
        s = lambda n, t, k, seed=0: v4[(n, t, seed)]["summary"][k]  # noqa: E731
        be = lambda n, seed=0: s(n, o, "break_even_dice", seed)  # noqa: E731
        row = lambda n, t, seed=0: v4[(n, t, seed)]["reproduce"]["primary_mean_record"]  # noqa: E731
        say("6 OCTA marks", f"the six networks mark {rng([s(n, o, 'pred_fraction') for n in SVC6], f3)} of a real one")
        say("6 OCTA reading 3", f"the four sets with capillaries score {rng([be(n) for n in CAP4], f3)}: where the earlier simulator stands by the same reading ({f3(be('kreitner'))}), below its pictures "
                                f"with a stroke label ({f3(be('kreitnerstroke'))}) and far above the null set ({f3(be('nullcurves'))}). The two trees-only sets score {f3(be('trees_export_svc'))} and {f3(be('trees_physics_svc'))}")
        say("6 OCTA rows below", f"So the {rng([row('kreitner', o) - row(n, o) for n in CAP4])} points by which the rows of the sets with capillaries lie below the earlier simulator's row")
        say("6 OCTA operating point", f"{rng([be(n) - row(n, o) for n in CAP4])} points lie between their rows and reading 3, against {pt(be('kreitner') - row('kreitner', o))} for the earlier simulator")
        say("6 OCTA surplus", f"(of their marked pixels only {rng([s(n, o, 'surplus_share_of_marks') for n in CAP4], pc1)} % lie outside the label)")
        low = [n for n in SVC6 if v4[(n, o, 0)]["best_of_the_grid"]["threshold"] == 0.05]
        at05 = next(x for x in v4[("units_export_svc", o, 0)]["sweep"] if x["threshold"] == 0.05)
        say("6 OCTA lowest threshold", f"for {len(low)} of the six sets the best threshold of the grid is its lowest (0.05), and there they still mark {f3(at05['marked_fraction'])} of the pixels (units_export_svc) "
                                       f"and gain {pt(at05['mean'] - row('units_export_svc', o))} points")
        say("3.1 at the graders' number", f"all six stand {rng([be(n) - be('nullcurves') for n in SVC6])} points above the null set")
        say("5.1 at the graders' number", f"by {pt(be('units_export_svc') - be('trees_export_svc'))} points (picture plane, units; {pt(be('units_export_svc', 1) - be('trees_export_svc', 1))} with seed 1), "
                                          f"{pt(be('units_physics_svc') - be('trees_physics_svc'))} (thin volume, units) and {pt(be('mesh_physics_svc') - be('trees_physics_svc'))} (thin volume, mesh)")
        say("5.2 at the graders' number", f"{pt(be('mesh_physics_svc') - be('meshnotwigs_physics_svc'))} points at the graders' number of pixels")
        say("5.3 at the graders' number", f"at the graders' number of pixels {pt(be('units_physics_svc') - be('mesh_physics_svc'))} points remain")
        say("4 at the graders' number", f"the two networks of trees_export_svc are still {pt(be('trees_export_svc') - be('trees_export_svc', 1))} points apart on OCTA-500 ({f3(be('trees_export_svc'))} and "
                                        f"{f3(be('trees_export_svc', 1))}), those of units_export_svc {pt(abs(be('units_export_svc') - be('units_export_svc', 1)))} ({f3(be('units_export_svc'))} and {f3(be('units_export_svc', 1))})")
        say("6 ROSE", f"the networks mark {rng([s(n, r_, 'pred_fraction') for n in SVC6], f3)} of the pixels where the graders mark {f3(s('units_export_svc', r_, 'label_fraction'))}, and the shares would "
                      f"allow a Dice of {rng([s(n, r_, 'ceiling') for n in SVC6], f3)}")
        gu = lambda k: s("units_export_svc", g, k)  # noqa: E731
        say("6 Giarratano", f"it would score {f3(gu('break_even_dice'))} instead of {f3(row('units_export_svc', g))}: {pt(gu('break_even_dice') - row('units_export_svc', g))} points")
        say("6 Giarratano bar", f"it is {pt(gu('break_even_dice') - s('nullcurves', g, 'break_even_dice'))} points above the null set ({f3(s('nullcurves', g, 'break_even_dice'))}) and "
                                f"{pt(gu('break_even_dice') - s('kreitner', g, 'break_even_dice'))} above the earlier simulator ({f3(s('kreitner', g, 'break_even_dice'))})")
        say("6 deep", f"The networks mark {f3(s('units_export_dvc', d, 'pred_fraction'))} and {f3(s('units_physics_dvc', d, 'pred_fraction'))}: "
                      f"{s('units_export_dvc', d, 'pred_fraction') / s('units_export_dvc', d, 'label_fraction'):.1f} and {s('units_physics_dvc', d, 'pred_fraction') / s('units_physics_dvc', d, 'label_fraction'):.1f} times the graders' share")
        say("8 OCTA far", f"{rng([s(n, o, 'line_marked_not_labelled') for n in CAP4], pc1)} % of their centre line has no labelled line within 3 px")
        say("8 OCTA rim", f"({rng([s(n, o, 'surplus_share_of_marks') for n in CAP4], pc1)} % of the marks) is rim ({rng([s(n, o, 'surplus_within_2px_of_label') for n in CAP4], pc)} % of it within 2 px of the label)")
        say("8 OCTA missed", f"They miss {rng([s(n, o, 'line_labelled_missed') for n in CAP4], pc)} % of the labelled lines")
        say("8 OCTA grey", f"(grey {rng([s(n, o, 'grey_line_labelled_missed') for n in CAP4], f2)} sd on the missed lines against {rng([s(n, o, 'grey_line_labelled_found') for n in CAP4], f2)} on the found ones)")
        say("8 OCTA beside", f"{rng([s(n, o, 'missing_within_2px_of_mark') for n in CAP4], pc)} % lie beside a mark")
        tp = lambda k: s("trees_physics_svc", o, k)  # noqa: E731
        say("8 OCTA trees thin volume", f"{pc1(tp('line_marked_not_labelled'))} % of its centre line is away from any label, {pc1(tp('surplus_share_of_marks'))} % of its marks are surplus and only "
                                        f"{pc(tp('surplus_within_2px_of_label'))} % of that is rim")
        say("8 OCTA trees picture plane", f"stands between ({pc1(s('trees_export_svc', o, 'line_marked_not_labelled'))} %; {pc(s('trees_export_svc', o, 'line_labelled_missed'))} % missed)")
        k_ = lambda k: s("kreitner", o, k)  # noqa: E731
        say("8 OCTA earlier", f"misses {pc(k_('line_labelled_missed'))} % of the labelled lines and has {pc1(k_('surplus_share_of_marks'))} % of surplus, nearly all of it rim ({pc(k_('surplus_within_2px_of_label'))} %)")
        say("8 ROSE found", f"(of the thick label {rng([s(n, r_, 'thick_found') for n in SVC6], f2)}; earlier simulator {f2(s('kreitner', r_, 'thick_found'))}) and most traced capillaries "
                            f"({rng([s(n, r_, 'thin_only_found_1px') for n in SVC6], f2)} of the thin-only lines")
        say("8 ROSE lines missed", f"Only {rng([s(n, r_, 'line_labelled_missed') for n in SVC6], pc)} % of the labelled lines have no mark within 3 px")
        say("8 ROSE marked not labelled", f"{rng([s(n, r_, 'line_marked_not_labelled') for n in SVC6], pc)} % of the centre line of the marks has no labelled line within 3 px, and "
                                          f"{rng([s(n, r_, 'marks_elsewhere') for n in SVC6], pc)} % of the marked pixels")
        say("8 ROSE missed pixels", f"Missed: {rng([s(n, r_, 'missing_share_of_label') for n in SVC6], pc)} % of the label's pixels, of which {rng([s(n, r_, 'missing_within_2px_of_mark') for n in SVC6], pc)} % lie within 2 px of a mark")
        say("8 Giarratano", f"({pc(gu('missing_share_of_label'))} % of the label's pixels unmarked) and marks {pc(gu('surplus_share_of_marks'))} % more than they did, {pc(gu('surplus_within_2px_of_label'))} % of it within 2 px")
        ph, ex = (lambda k: s("units_physics_dvc", d, k)), (lambda k: s("units_export_dvc", d, k))  # noqa: E731
        say("8 deep thin volume", f"{pc(ph('marks_inside_zone'))} % of its marks lie in the zone; it marks {f2(ph('marked_inside_zone'))} of the zone and {f2(ph('marked_outside_zone'))} of the rest")
        say("8 deep picture plane", f"marks less of the zone ({f2(ex('marked_inside_zone'))}) and about as much of the rest ({f2(ex('marked_outside_zone'))}): {pc(ex('marks_inside_zone'))} % of its marks lie in the zone, and it "
                                    f"misses {pc(ex('line_labelled_missed'))} % of the labelled lines")
        say("8 deep bar", f"({pc(s('nullcurves', d, 'marks_inside_zone'))} % and {pc(s('kreitner', d, 'marks_inside_zone'))} % of their marks")
        say("8 deep own validation", f"reaches a cl-F1@3 of {f3(v4[('units_physics_dvc', d, 0)]['threshold']['score_mine'])} and the picture-plane one {f3(v4[('units_export_dvc', d, 0)]['threshold']['score_mine'])}")

    # ---- from my own application of the reverse-test networks
    v5 = OUT / "v5"
    if (v5 / f"giarratano__{SVC6[-1]}.json").exists():
        oc = {n: json.loads((v5 / f"octa500_3m__{n}.json").read_text())["summary"] for n in SVC6}
        gi = {n: json.loads((v5 / f"giarratano__{n}.json").read_text()) for n in SVC6}
        real_o = json.loads((v5 / "real__octa500_3m.json").read_text())["summary"]["dice"]["mean"]
        mm = lambda dct, k: dct[k]["mean"]  # noqa: E731
        say("7.1 range", f"it scores {rng([mm(oc[n], 'dice') for n in SVC6], f3)} against the sets' own `large` label")
        say("7.1 recall", f"(cl-rec@3 {rng([mm(oc[n], 'cl_recall') for n in SVC6], f3)})")
        say("7.1 marks", f"It marks {rng([mm(oc[n], 'pred_fraction') for n in SVC6], f3)} of a picture where the label marks {rng([mm(oc[n], 'label_fraction') for n in SVC6], f3)}; "
                         f"{rng([mm(oc[n], 'far_line_share') for n in SVC6], pc)} % of its centre line has no labelled large vessel within 3 px")
        say("7.1 trees", f"it marks {mm(oc['trees_export_svc'], 'pred_fraction') / mm(oc['trees_export_svc'], 'label_fraction'):.1f} (picture plane) and "
                         f"{mm(oc['trees_physics_svc'], 'pred_fraction') / mm(oc['trees_physics_svc'], 'label_fraction'):.1f} (thin volume) times the label")
        say("7.1 units export", f"it finds {pc(mm(oc['units_export_svc'], 'large_found'))} % of the large label and puts {pc(mm(oc['units_export_svc'], 'pred_in_thick_not_large'))} % of its marks on smaller vessels")
        say("7.1 disagreement", f"by {rng([real_o - mm(oc[n], 'dice') for n in SVC6])} points of Dice more than it disagrees with the graders")
        ue = gi["units_export_svc"]["tiles"]
        say("7.2 units export", f"{f3(mm(ue['all'], 'dice'))} over all tiles ({f3(mm(ue['centre'], 'dice'))} at the fovea, {f3(mm(ue['beside'], 'dice'))} beside it), cl-F1@1 {f3(mm(ue['all'], 'cl_f1_t1'))}. "
                                f"{pc(mm(ue['all'], 'precision'))} % of its marks lie on the set's label")
        say("7.2 too large", f"the network marks {f3(mm(ue['all'], 'pred_fraction'))} of a tile and the label {f3(mm(ue['all'], 'label_fraction'))}. A network that has learned the rater's width finds the set's `all` label "
                             f"{pc(mm(ue['all'], 'label_fraction') / mm(ue['all'], 'pred_fraction') - 1)} % too large")
        tv = ["units_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
        say("7.2 thin volume", f"are read worse than real regions: {rng([mm(gi[n]['tiles']['all'], 'dice') for n in tv], f3)}")
        say("7.2 thin volume found", f"({rng([mm(gi[n]['tiles']['all'], 'recall_wide') for n in tv], f2)}) and {rng([mm(gi[n]['tiles']['all'], 'recall_capillary') for n in tv], f2)} of its capillary part")
        say("7.2 thin volume grey", f"(grey {rng([mm(gi[n]['tiles']['all'], 'grey_capillary_missed') for n in tv], f2)} sd; {rng([mm(gi[n]['tiles']['all'], 'grey_capillary_found') for n in tv], f2)} where it marks)")
        say("7.2 thin volume marks", f"It marks {rng([mm(gi[n]['tiles']['all'], 'pred_fraction') for n in tv], f3)} of a tile where the label marks {rng([mm(gi[n]['tiles']['all'], 'label_fraction') for n in tv], f3)}")
        say("7.2 not there", f"{rng([1 - mm(gi[n]['tiles']['all'], 'recall_capillary') for n in tv], pc)} % of that label's capillary part is not there")
        te, tph = gi["trees_export_svc"]["tiles"], gi["trees_physics_svc"]["tiles"]
        say("7.2 trees", f"({f3(mm(te['beside'], 'dice'))} and {f3(mm(tph['beside'], 'dice'))}: wide vessels on a dark ground) and badly at it ({f3(mm(te['centre'], 'dice'))} and {f3(mm(tph['centre'], 'dice'))})")
        say("7.2 trees middle", f"(the label marks {f3(mm(te['centre'], 'label_fraction'))} and {f3(mm(tph['centre'], 'label_fraction'))} of it) the network marks {f3(mm(te['centre'], 'pred_fraction'))} and "
                                f"{f3(mm(tph['centre'], 'pred_fraction'))}")
        caps = ["units_export_svc"] + tv
        say("7.2 whole", f"the sets with capillaries score {rng([mm(gi[n]['tiles']['all'], 'dice') - mm(gi[n]['whole']['summary'], 'dice') for n in caps])} points lower than as tiles, and the two trees-only sets higher "
                         f"({f3(mm(gi['trees_export_svc']['whole']['summary'], 'dice'))} and {f3(mm(gi['trees_physics_svc']['whole']['summary'], 'dice'))})")

    found = sum(c["found"] for c in checks)
    print(f"sentences made again: {len(checks)}; found in the report as computed: {found}")
    for c in checks:
        if not c["found"]:
            print(f"  NOT FOUND [{c['where']}]: {c['fragment']}")
    (OUT / "v7_prose.json").write_text(json.dumps(checks, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
