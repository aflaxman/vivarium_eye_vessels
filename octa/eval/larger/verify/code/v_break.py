"""E35, the checker: attempts to break the reading.  Every number here is a PROBE, written after the numbers of the
experiment were seen; none is a reading by a rule of the addendum and none makes or unmakes a word.
Standard library only; it uses the Cell class of v_third.py (scores from the kept counts)."""
from __future__ import annotations

import itertools
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_third as T  # noqa: E402

cells, pres, zeros, problems = T.load()
assert not problems
SMALL, WIDER, NETS, SCR, PRO, CUR = T.SMALL, T.WIDER, T.NETS, T.SCRATCH, T.PROJECT, T.CURVES
mean, FLOOR = T.mean, T.FLOOR
TT = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 10: 2.262}
out: dict = {}


def st(xs):
    xs = list(xs)
    n = len(xs)
    m = mean(xs)
    s = math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else float("nan")
    h = TT[n] * s / math.sqrt(n) if n in TT and n > 1 else float("nan")
    return {"n": n, "m": m, "s": s, "h": h, "lo": m - h, "hi": m + h, "x": xs}


def scorer(mode="own", eyes=None, fixed=None):
    """S(n, a, v, d) under one way of taking the threshold; `eyes`: the indices of the validation eyes that are used."""
    def S(n, a, v, d):
        c = cells[(n, a, v, d)]
        if fixed is not None:
            xs = [row[T.index_of(c.thr, fixed)] for row in c.table]
        else:
            xs = c.readings[mode]
        if eyes is not None:
            xs = [xs[i] for i in eyes]
        return mean(xs)
    return S


def r2_word(S, draws6=(0, 1, 2, 3, 4, 5), scratch=SCR, e_draws=(0, 1, 2)):
    def G(n, d):
        return mean(S(n, a, "fast", d) for a in PRO) - mean(S(n, a, "fast", d) for a in scratch)
    dd = st([G(WIDER, d) - G(SMALL, d) for d in draws6])
    E = {n: mean(S(n, "scratch", "fastlong", d) - S(n, "scratch", "fast", d) for d in e_draws) for n in NETS}
    m, h = dd["m"], dd["h"]
    if m - h > 0 and m >= FLOOR:
        w = "worth more with the wider network"
    elif m + h < 0 and m <= -FLOOR:
        w = "worth less with the wider network"
    else:
        w = "no change of the gain shown"
    first = w
    ed = E[WIDER] - E[SMALL]
    if w != "no change of the gain shown" and abs(ed) >= abs(m) / 2:
        w = "not told apart (the replaced word)"
    return {"word": w, "before_the_replacement": first, "m": m, "h": h, "lo": m - h, "E_diff": ed, "half_m": abs(m) / 2, "n": dd["n"],
            "G_small": mean(G(SMALL, d) for d in draws6), "G_wider": mean(G(WIDER, d) for d in draws6)}


def r1_word(S, n, draws6=(0, 1, 2, 3, 4, 5), g2_draws=(0, 1, 2), scratch=SCR):
    g = st([mean(S(n, a, "fast", d) for a in PRO) - mean(S(n, a, "fast", d) for a in scratch) for d in draws6])
    g2 = mean(mean(S(n, a, "fast", d) for a in PRO) - S(n, "scratch", "fastlong", d) for d in g2_draws)
    w = "gain" if g["lo"] > 0 and g["m"] >= FLOOR else "cost" if g["hi"] < 0 and g["m"] <= -FLOOR else "no gain or cost shown"
    if w == "gain" and g2 < FLOOR:
        w = "a gain ... that twice the steps close"
    return {"word": w, "G": g["m"], "h": g["h"], "G2": g2}


def r4_word(S, n, v, d3=(0, 1, 2)):
    m_set = {X: mean(S(n, a, v, d) for a in T.SETS[X] for d in d3) for X in T.SETS}
    w_p, w_c = m_set["N"] - m_set["U"], m_set["C2"] - m_set["C1"]
    ac = [m_set["U"] - m_set["C1"], m_set["U"] - m_set["C2"], m_set["N"] - m_set["C1"], m_set["N"] - m_set["C2"]]
    D = mean(ac)
    pc = st([mean(S(n, a, v, d) for a in PRO) - mean(S(n, a, v, d) for a in CUR) for d in d3])
    bs = []
    for s in (0, 1):
        ms = {X: mean(S(n, f"{X}_s{s}", v, d) for d in d3) for X in T.SETS}
        bs.append((ms["U"] + ms["N"]) / 2 - (ms["C1"] + ms["C2"]) / 2)
    conds = [all(x > 0 for x in ac) or all(x < 0 for x in ac), min(abs(x) for x in ac) > max(abs(w_p), abs(w_c)), abs(D) >= FLOOR,
             (abs(D) > pc["h"]) if len(d3) > 1 else True, all(b * D > 0 for b in bs)]
    return {"word": "the kinds differ" if all(conds) else "no difference shown", "D": D, "h_K": pc["h"], "conds": conds, "w_P": w_p, "w_C": w_c, "smallest_across": min(abs(x) for x in ac)}


S0 = scorer()
# ---------------------------------------------------------------- Q1
q1 = {"as_read": r2_word(S0)}
q1["without_one_draw_of_the_labelled_images"] = {}
for drop in range(6):
    ds = tuple(d for d in range(6) if d != drop)
    q1["without_one_draw_of_the_labelled_images"][f"without draw {drop}"] = r2_word(S0, ds, e_draws=tuple(d for d in (0, 1, 2) if d != drop))
q1["one_initialisation_alone"] = {a: r2_word(S0, scratch=[a]) for a in SCR}
q1["thresholds"] = {"the wider grid": r2_word(scorer("wide")), "each run's best of the 103": r2_word(scorer("best")),
                    **{f"every run at {t}": r2_word(scorer(fixed=t)) for t in (0.3, 0.4, 0.5, 0.6)}}
loo2 = [r2_word(scorer(eyes=[i for i in range(10) if i not in pair]))["word"] for pair in itertools.combinations(range(10), 2)]
q1["without_two_validation_eyes_45_readings"] = {w: loo2.count(w) for w in sorted(set(loo2))}
loo1 = [r2_word(scorer(eyes=[i for i in range(10) if i != k])) for k in range(10)]
q1["without_one_validation_eye"] = {"words": sorted({x["word"] for x in loo1}), "m": [min(x["m"] for x in loo1), max(x["m"] for x in loo1)],
                                    "margin_of_E_diff_over_half_m": [min(x["E_diff"] - x["half_m"] for x in loo1), max(x["E_diff"] - x["half_m"] for x in loo1)],
                                    "margin_of_m_over_the_floor": [min(x["m"] - FLOOR for x in loo1), max(x["m"] - FLOOR for x in loo1)]}
per_eye = []
for k in range(10):
    Sk = scorer(eyes=[k])
    per_eye.append(mean((mean(Sk(WIDER, a, "fast", d) for a in PRO) - mean(Sk(WIDER, a, "fast", d) for a in SCR)) - (mean(Sk(SMALL, a, "fast", d) for a in PRO) - mean(Sk(SMALL, a, "fast", d) for a in SCR)) for d in range(6)))
q1["DD_of_each_validation_eye_alone"] = {"per_eye": dict(zip(T.SCORED, per_eye)), "eyes_above_zero": sum(x > 0 for x in per_eye), "over_the_ten_eyes_as_units": st(per_eye)}
# where DD sits
P = {n: [mean(S0(n, a, "fast", d) for a in PRO) for d in range(6)] for n in NETS}
Sc = {n: [mean(S0(n, a, "fast", d) for a in SCR) for d in range(6)] for n in NETS}
q1["where_DD_sits"] = {"P_wider_minus_P_small": st([P[WIDER][d] - P[SMALL][d] for d in range(6)]), "Scr_small_minus_Scr_wider": st([Sc[SMALL][d] - Sc[WIDER][d] for d in range(6)]),
                       "P_mean": {n: mean(P[n]) for n in NETS}, "Scr_mean": {n: mean(Sc[n]) for n in NETS}}
# E per draw and its own interval
E = {n: [S0(n, "scratch", "fastlong", d) - S0(n, "scratch", "fast", d) for d in range(3)] for n in NETS}
q1["E_wider_minus_E_small_per_draw"] = st([E[WIDER][d] - E[SMALL][d] for d in range(3)])
q1["E_per_draw"] = E
# the from-scratch arm, cell values side by side (three draws, both initialisations where there are two)
side = {}
for n in NETS:
    side[n] = {"scratch and scratch_b, 0.002, 600 steps": [[S0(n, a, "fast", d) for a in SCR] for d in range(3)],
               "scratch, 0.002, 1,200 steps": [S0(n, "scratch", "fastlong", d) for d in range(3)],
               "scratch and scratch_b, 0.0003, 600 steps": [[S0(n, a, "slow", d) for a in SCR] for d in range(3)],
               "mean of the six cells at 0.002, 600 steps": mean(S0(n, a, "fast", d) for a in SCR for d in range(3)),
               "mean of the three cells at 0.002, 1,200 steps": mean(S0(n, "scratch", "fastlong", d) for d in range(3)),
               "mean of the six cells at 0.0003, 600 steps": mean(S0(n, a, "slow", d) for a in SCR for d in range(3)),
               "this project's four starts, 0.002, mean over draws 0 to 2": mean(S0(n, a, "fast", d) for a in PRO for d in range(3)),
               "this project's four starts, 0.0003, mean over draws 0 to 2": mean(S0(n, a, "slow", d) for a in PRO for d in range(3)),
               "the curves' four starts, 0.002, mean over draws 0 to 2": mean(S0(n, a, "fast", d) for a in CUR for d in range(3)),
               "the curves' four starts, 0.0003, mean over draws 0 to 2": mean(S0(n, a, "slow", d) for a in CUR for d in range(3)),
               "per draw: scratch at 0.0003 minus scratch at 0.002 (both initialisations, 600 steps)": [mean(S0(n, a, "slow", d) for a in SCR) - mean(S0(n, a, "fast", d) for a in SCR) for d in range(3)],
               "end loss, from scratch, 0.002/600, 0.002/1200, 0.0003/600": [mean(cells[(n, a, "fast", d)].r["loss_last"] for a in SCR for d in range(3)),
                                                                           mean(cells[(n, "scratch", "fastlong", d)].r["loss_last"] for d in range(3)),
                                                                           mean(cells[(n, a, "slow", d)].r["loss_last"] for a in SCR for d in range(3))]}
q1["the_from_scratch_arm_side_by_side"] = side
out["Q1"] = q1
# ---------------------------------------------------------------- R1
r1 = {}
for n in NETS:
    r1[n] = {"as_read": r1_word(S0, n), "one_initialisation_alone": {a: r1_word(S0, n, scratch=[a]) for a in SCR},
             "G2_without_one_of_its_three_draws": {f"without draw {k}": r1_word(S0, n, g2_draws=tuple(d for d in range(3) if d != k)) for k in range(3)},
             "thresholds": {"best": r1_word(scorer("best"), n), **{f"every run at {t}": r1_word(scorer(fixed=t), n) for t in (0.4, 0.5)}},
             "G2_per_draw": st([mean(S0(n, a, "fast", d) for a in PRO) - S0(n, "scratch", "fastlong", d) for d in range(3)])}
out["R1"] = r1
# ---------------------------------------------------------------- Q2
q2 = {}
for n in NETS:
    for v in ("fast", "slow"):
        key = f"{n}|{v}"
        q2[key] = {"as_read": r4_word(S0, n, v), "thresholds": {"best": r4_word(scorer("best"), n, v), **{f"every run at {t}": r4_word(scorer(fixed=t), n, v) for t in (0.3, 0.4, 0.5, 0.6)}},
                   "without_one_draw": {f"without draw {k}": r4_word(S0, n, v, tuple(d for d in range(3) if d != k)) | {"note": "two draws: h_K with t = 12.706"} for k in range(3)}}
        loo = [r4_word(scorer(eyes=[i for i in range(10) if i not in pair]), n, v)["word"] for pair in itertools.combinations(range(10), 2)]
        q2[key]["without_two_validation_eyes_45_readings"] = {w: loo.count(w) for w in sorted(set(loo))}
        # every pairing of one project start with one curve start, per draw
        pairs = [S0(n, a, v, d) - S0(n, b, v, d) for a in PRO for b in CUR for d in range(3)]
        q2[key]["the_48_differences_start_by_start_and_draw_by_draw"] = {"lowest": min(pairs), "highest": max(pairs), "above_zero": sum(x > 0 for x in pairs), "at_or_above_0.010": sum(x >= 0.010 for x in pairs)}
        pe = []
        for k in range(10):
            Sk = scorer(eyes=[k])
            pe.append(mean(mean(Sk(n, a, v, d) for a in PRO) - mean(Sk(n, a, v, d) for a in CUR) for d in range(3)))
        q2[key]["D_of_each_validation_eye_alone"] = {"per_eye": dict(zip(T.SCORED, pe)), "eyes_above_zero": sum(x > 0 for x in pe), "over_the_ten_eyes_as_units": st(pe)}
        q2[key]["end_loss"] = {"project": [min(cells[(n, a, v, d)].r["loss_last"] for a in PRO for d in range(3)), max(cells[(n, a, v, d)].r["loss_last"] for a in PRO for d in range(3))],
                               "curves": [min(cells[(n, a, v, d)].r["loss_last"] for a in CUR for d in range(3)), max(cells[(n, a, v, d)].r["loss_last"] for a in CUR for d in range(3))],
                               "project_mean": mean(cells[(n, a, v, d)].r["loss_last"] for a in PRO for d in range(3)), "curves_mean": mean(cells[(n, a, v, d)].r["loss_last"] for a in CUR for d in range(3))}
        q2[key]["score_on_the_five_trained_images"] = {"project_mean": mean(cells[(n, a, v, d)].r["select_score"] for a in PRO for d in range(3)), "curves_mean": mean(cells[(n, a, v, d)].r["select_score"] for a in CUR for d in range(3))}
out["Q2"] = q2
# ---------------------------------------------------------------- how large a difference would have been caught: by the spread that was measured
rng = random.Random(20261205)


def power_r4(delta, sd_draw, sd_set, n_sim=40000):
    """P(the rule gives 'the kinds differ') when the true difference between the kinds is delta: the three draws of the labelled images scatter with sd_draw
    around it, each of the four sets has a shift of its own with sd_set (it moves the four across and the two inside), seeds are not modelled."""
    hit = 0
    for _ in range(n_sim):
        shift = {X: rng.gauss(0.0, sd_set) for X in ("U", "N", "C1", "C2")}
        base = delta + (shift["U"] + shift["N"]) / 2 - (shift["C1"] + shift["C2"]) / 2
        x = [base + rng.gauss(0.0, sd_draw) for _ in range(3)]
        m = sum(x) / 3
        s = math.sqrt(sum((v - m) ** 2 for v in x) / 2)
        hk = 4.303 * s / math.sqrt(3)
        ac = [m + (shift[a] - (shift["U"] + shift["N"]) / 2) - (shift[b] - (shift["C1"] + shift["C2"]) / 2) for a in ("U", "N") for b in ("C1", "C2")]
        w_p, w_c = abs(shift["N"] - shift["U"]), abs(shift["C2"] - shift["C1"])
        if (all(v > 0 for v in ac) or all(v < 0 for v in ac)) and min(abs(v) for v in ac) > max(w_p, w_c) and abs(m) >= FLOOR and abs(m) > hk:
            hit += 1
    return hit / n_sim


sd_draws = {k: T.rules(cells, zeros, "own", None)["R4"][k]["P_minus_C"]["s"] for k in ("unet|fast", "unet|slow", "unet_w32|fast", "unet_w32|slow")}
inside = [abs(T.rules(cells, zeros, "own", None)["R4"][k][w]) for k in sd_draws for w in ("w_P", "w_C")]
sd_set = math.sqrt(mean(x * x for x in inside) / 2)  # a difference of two set shifts has twice the variance of one
res = {"sd_of_P_minus_C_over_the_three_draws": sd_draws, "the_eight_differences_inside_a_kind": inside, "sd_of_one_set_shift_from_them": sd_set, "power": {}}
for sd_d in (0.0016,):
    for delta in (0.006, 0.008, 0.009, 0.010, 0.011, 0.012, 0.013, 0.015):
        res["power"][f"true difference {delta:.3f}"] = power_r4(delta, sd_d, sd_set)
out["how_large_a_difference_between_the_kinds_would_have_been_caught"] = res


def power_r2(delta, sd, n=6, t=2.571, n_sim=40000):
    hit = 0
    for _ in range(n_sim):
        x = [rng.gauss(delta, sd) for _ in range(n)]
        m = sum(x) / n
        s = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
        if m - t * s / math.sqrt(n) > 0 and m >= FLOOR:
            hit += 1
    return hit / n_sim


sd_dd = T.rules(cells, zeros, "own", None)["R2"]["DD"]["s"]
out["how_large_a_change_of_the_gain_would_have_been_worded_before_the_replacement"] = {"sd_of_DD_over_the_six_draws": sd_dd,
    "power": {f"true change {d:.3f}": power_r2(d, sd_dd) for d in (0.005, 0.008, 0.010, 0.0113, 0.013, 0.015, 0.020)}}
# ---------------------------------------------------------------- a training that went wrong?
odd = []
for (n, a, v, d), c in cells.items():
    if a == "scratch_as_file":
        continue
    kind = "scratch" if a in SCR else "project" if a in PRO else "curves"
    group = [cells[(n, b, v, d)].s("own") for b in (SCR if kind == "scratch" else PRO if kind == "project" else CUR) if (n, b, v, d) in cells]
    med = sorted(group)[len(group) // 2] if len(group) % 2 else mean(sorted(group)[len(group) // 2 - 1: len(group) // 2 + 1])
    dev = c.s("own") - med
    r = c.r
    tail = r["losses"][-100:]
    odd.append({"cell": f"{n} {v} d{d} {a}", "kind": kind, "S": c.s("own"), "from_the_median_of_its_arm_on_that_draw": dev, "end_loss": r["loss_last"], "largest_loss_of_the_last_100_steps": max(tail),
                "nothing_marked": r["output_check"]["pictures_with_nothing_marked"], "ceiling": r["output_check"]["ceiling"], "saturated": r["output_check"]["saturated_at_one"],
                "lowest_eye": min(c.readings["own"]), "marked_over_labelled_on_validation": r["summary"]["pred_fraction"]["mean"] / r["summary"]["label_fraction"]["mean"]})
pre_arms = [o for o in odd if o["kind"] != "scratch"]
out["a_training_that_went_wrong"] = {
    "pre-trained arms: largest distance of a cell from the median of its four on that draw": max(abs(o["from_the_median_of_its_arm_on_that_draw"]) for o in pre_arms),
    "pre-trained cells more than 0.006 from that median": [o["cell"] for o in pre_arms if abs(o["from_the_median_of_its_arm_on_that_draw"]) > 0.006],
    "cells with a picture on which nothing is marked": [o["cell"] for o in odd if o["nothing_marked"]], "cells with a ceiling": [o["cell"] for o in odd if o["ceiling"]],
    "lowest Dice of one validation eye in any cell": min((o["lowest_eye"], o["cell"]) for o in odd), "lowest S": min((o["S"], o["cell"]) for o in odd), "highest S": max((o["S"], o["cell"]) for o in odd),
    "marked over labelled share on the validation eyes": [min(o["marked_over_labelled_on_validation"] for o in odd), max(o["marked_over_labelled_on_validation"] for o in odd)],
    "largest loss in the last 100 steps of any cell at 0.002": max((o["largest_loss_of_the_last_100_steps"], o["cell"]) for o in odd if " fast" in o["cell"] or "fastlong" in o["cell"]),
    "from-scratch cells: the two initialisations of a draw apart (largest)": max((abs(cells[(n, "scratch", v, d)].s("own") - cells[(n, "scratch_b", v, d)].s("own")), f"{n} {v} d{d}") for n in NETS for v in ("fast", "slow") for d in range(6) if (n, "scratch_b", v, d) in cells),
}
# per validation eye: its mean Dice over all cells, for a look at an eye that stands out
eye_mean = {sid: mean(c.readings["own"][i] for key, c in cells.items()) for i, sid in enumerate(T.SCORED)}
out["mean_dice_of_each_validation_eye_over_all_cells"] = eye_mean
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
print("written")
