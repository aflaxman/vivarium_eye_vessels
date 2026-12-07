"""E35, the checker's own computation of every number that section 4 of the addendum reads.

Written from the addendum (sections 4, 5 and 10) and from the field names of the records, BEFORE the
table maker (build/code/lg_tables.py), the build's results, the colleague's code or the colleague's
answer were read.  Standard library only.  It reads the records where they lie and writes nothing but
its own output file.

Scores are formed from the kept counts (pixels marked, labelled, both, at 103 thresholds), with the
threshold chosen here by the harness's rule on the five trained images; the record's own Dice per eye
and its own threshold are then held against that (a difference is reported, not mended).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

EVAL = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval")
RUNS = EVAL / "larger/build/runs"
ADDENDUM = EVAL / "larger/build/addendum.md"

T = {6: 2.571, 5: 2.776, 4: 3.182, 3: 4.303}
FLOOR = 0.010
TRAINED_OUT = 0.005
HARNESS_GRID = [round(0.05 * i, 2) for i in range(1, 20)]
WIDER_ADDS = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]
TIE = 0.002
SMALL, WIDER = "unet", "unet_w32"
NETS = [SMALL, WIDER]
SCRATCH = ["scratch", "scratch_b"]
PROJECT = ["U_s0", "U_s1", "N_s0", "N_s1"]
CURVES = ["C1_s0", "C1_s1", "C2_s0", "C2_s1"]
SETS = {"U": ["U_s0", "U_s1"], "N": ["N_s0", "N_s1"], "C1": ["C1_s0", "C1_s1"], "C2": ["C2_s0", "C2_s1"]}
SCORED = [str(i) for i in range(10441, 10451)]


def mean(xs):
    xs = list(xs)
    return math.fsum(xs) / len(xs)


def stats(xs):
    """mean, sd (n - 1), half width with the t of the addendum."""
    xs = list(xs)
    n = len(xs)
    m = mean(xs)
    s = math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (n - 1))
    h = T[n] * s / math.sqrt(n)
    return {"n": n, "m": m, "s": s, "h": h, "lo": m - h, "hi": m + h, "x": xs}


def dice(both, marked, labelled):
    den = marked + labelled
    return (2.0 * both) / den if den > 0 else 1.0


def harness_choice(thresholds, scores):
    """Of the thresholds within 0.002 of the best score the one nearest 0.5, the higher on a draw."""
    top = max(scores)
    near = [(abs(t - 0.5), -t, t, s) for t, s in zip(thresholds, scores) if s >= top - TIE]
    _, _, thr, score = min(near)
    return thr, score


def index_of(thresholds, value):
    hits = [i for i, t in enumerate(thresholds) if abs(t - value) < 1e-12]
    if len(hits) != 1:
        raise SystemExit(f"threshold {value} stands {len(hits)} times among the kept thresholds")
    return hits[0]


class Cell:
    """One record with counts: its Dice per eye under each way of taking the threshold."""

    def __init__(self, path: Path):
        self.path = path
        self.r = r = json.loads(path.read_text())
        self.name = r["name"]
        c = r["counts"]
        self.thr = c["thresholds"]
        self.scored = c["scored"]
        self.sids = [p["sid"] for p in self.scored]
        self.problems = []
        if len(self.thr) != 103:
            self.problems.append(f"{len(self.thr)} thresholds kept")
        if self.sids != SCORED:
            self.problems.append(f"scored eyes of the counts are {self.sids}")
        if [p["sid"] for p in r["per_image"]] != SCORED or r.get("scored_ids") != SCORED:
            self.problems.append("scored eyes of the record are not the ten validation eyes in order")
        # Dice of every validation eye at every kept threshold
        self.table = [[dice(p["both"][i], p["marked"][i], p["labelled"]) for i in range(len(self.thr))] for p in self.scored]
        self.mean_at = [mean(row[i] for row in self.table) for i in range(len(self.thr))]
        self.best_i = max(range(len(self.thr)), key=lambda i: (self.mean_at[i], -abs(self.thr[i] - 0.5)))
        self.readings = {}
        if "trained" in c:  # a cell on real labels: the threshold is chosen here from the five trained images
            tr = c["trained"]
            tr_table = [[dice(p["both"][i], p["marked"][i], p["labelled"]) for i in range(len(self.thr))] for p in tr]
            tr_mean = [mean(row[i] for row in tr_table) for i in range(len(self.thr))]
            own_i = [index_of(self.thr, t) for t in HARNESS_GRID]
            thr_own, sc_own = harness_choice(HARNESS_GRID, [tr_mean[i] for i in own_i])
            wide_grid = sorted(HARNESS_GRID + WIDER_ADDS)
            wide_i = [index_of(self.thr, t) for t in wide_grid]
            thr_wide, sc_wide = harness_choice(wide_grid, [tr_mean[i] for i in wide_i])
            self.thr_own, self.thr_wide = thr_own, thr_wide
            self.select_own, self.select_wide = sc_own, sc_wide
            self.readings["own"] = [row[index_of(self.thr, thr_own)] for row in self.table]
            self.readings["wide"] = [row[index_of(self.thr, thr_wide)] for row in self.table]
            self.trained_sids = [p["sid"] for p in tr]
            self.labelled_share_trained = math.fsum(p["labelled"] for p in tr) / math.fsum(p["pixels"] for p in tr)
            # held against the record
            if abs(r["threshold"] - thr_own) > 1e-12:
                self.problems.append(f"threshold of the record {r['threshold']} is not the one chosen here {thr_own}")
            if abs(r["select_score"] - sc_own) > 1e-9:
                self.problems.append(f"select_score {r['select_score']} against {sc_own}")
            w = r["wider_grid"]
            if abs(w["threshold"] - thr_wide) > 1e-12:
                self.problems.append(f"wider-grid threshold of the record {w['threshold']} is not {thr_wide}")
            dw = max(abs(a["dice"] - b) for a, b in zip(w["per_image"], self.readings["wide"]))
            if dw > 1e-12:
                self.problems.append(f"wider-grid Dice per eye differs by {dw}")
            self.diff_wide = dw
        else:  # a pre-training or a reading with no label: the threshold is the record's
            self.thr_own = r["threshold"]
            self.readings["own"] = [row[index_of(self.thr, self.thr_own)] for row in self.table]
        self.readings["best"] = [row[self.best_i] for row in self.table]
        d = max(abs(a["dice"] - b) for a, b in zip(r["per_image"], self.readings["own"]))
        self.diff_own = d
        if d > 1e-12:
            self.problems.append(f"Dice per eye at the record's threshold differs from the counts by {d}")
        if abs(r["summary"]["dice"]["mean"] - mean(self.readings["own"])) > 1e-12:
            self.problems.append("summary.dice.mean is not the mean of the ten")

    def s(self, reading: str, leave: int | None = None) -> float:
        xs = self.readings[reading]
        if leave is not None:
            xs = [x for i, x in enumerate(xs) if i != leave]
        return mean(xs)


def load():
    cells, pres, zeros = {}, {}, {}
    problems = []
    for p in sorted(RUNS.glob("*.json")):
        parts = p.stem.split("__")
        if parts[0] != "larger":
            problems.append(f"{p.name}: not a record of this experiment by its name")
            continue
        if parts[1] in ("fast", "slow", "fastlong"):
            variant, test, net, k, d, start = parts[1:]
            c = Cell(p)
            r = c.r
            want = (r["variant"], r["test_set"], r["net"], f"k{r['k']}", f"d{r['draw']}", r["init"])
            if want != (variant, test, net, k, d, start):
                problems.append(f"{p.name}: the fields say {want}")
            cells[(net, start, variant, int(d[1:]))] = c
        elif parts[1] in ("pre", "precheck"):
            c = Cell(p)
            pres[(parts[1], parts[4], parts[2], int(parts[5][1:]))] = c  # (kind, net, set, seed)
        elif parts[1] == "zero":
            c = Cell(p)
            r = c.r
            r2 = r["reading_2"]
            if [q["sid"] for q in r2["per_image"]] != SCORED:
                problems.append(f"{p.name}: reading 2 is not of the ten validation eyes")
            c.readings["train140"] = [q["dice"] for q in r2["per_image"]]
            # reading 2 from the counts, at its threshold
            from_counts = [row[index_of(c.thr, r2["threshold"])] for row in c.table]
            d2 = max(abs(a - b) for a, b in zip(from_counts, c.readings["train140"]))
            if d2 > 1e-12:
                problems.append(f"{p.name}: reading 2 differs from the counts by {d2}")
            zeros[(parts[3], parts[4] + "_" + parts[5] if len(parts) > 5 else parts[4])] = c
        else:
            problems.append(f"{p.name}: a name of no known kind")
    for c in list(cells.values()) + list(pres.values()) + list(zeros.values()):
        for q in c.problems:
            problems.append(f"{c.path.name}: {q}")
    return cells, pres, zeros, problems


def rules(cells, zeros, reading: str, leave: int | None):
    """Every number and word of R1 to R6 under one way of taking the scores."""

    def S(n, a, v, d):
        return cells[(n, a, v, d)].s(reading, leave)

    def Scr(n, v, d):
        return mean(S(n, a, v, d) for a in SCRATCH)

    def P(n, v, d):
        return mean(S(n, a, v, d) for a in PROJECT)

    def C(n, v, d):
        return mean(S(n, a, v, d) for a in CURVES)

    out = {}
    d6, d3 = [0, 1, 2, 3, 4, 5], [0, 1, 2]

    # R6
    r6 = {}
    for n in NETS:
        per = [S(n, "scratch", "fastlong", d) - S(n, "scratch", "fast", d) for d in d3]
        e = mean(per)
        r6[n] = {"E": e, "per_draw": per, "trained_out": abs(e) < TRAINED_OUT,
                 "word": "trained out to within half a point" if abs(e) < TRAINED_OUT
                 else "AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E"}
    out["R6"] = r6

    # R1
    r1 = {}
    G = {}
    for n in NETS:
        G[n] = [P(n, "fast", d) - Scr(n, "fast", d) for d in d6]
        st = stats(G[n])
        m, h = st["m"], st["h"]
        if m - h > 0 and m >= FLOOR:
            word = "gain"
        elif m + h < 0 and m <= -FLOOR:
            word = "cost"
        else:
            word = "no gain or cost shown"
        g2per = [P(n, "fast", d) - S(n, "scratch", "fastlong", d) for d in d3]
        g2 = mean(g2per)
        first = word
        if word == "gain" and g2 < FLOOR:
            word = "a gain over training from scratch at the same steps that twice the steps close"
        cg = stats([C(n, "fast", d) - Scr(n, "fast", d) for d in d3])
        pg3 = stats([P(n, "fast", d) - Scr(n, "fast", d) for d in d3])
        r1[n] = {"G": st, "word_before_G2": first, "G2": g2, "G2_per_draw": g2per, "G2_stats": stats(g2per),
                 "word": word, "curves_gain_draws_0_2": cg, "project_gain_draws_0_2": pg3,
                 "P_per_draw": [P(n, "fast", d) for d in d6], "Scr_per_draw": [Scr(n, "fast", d) for d in d6],
                 "scratch_per_draw": [S(n, "scratch", "fast", d) for d in d6],
                 "scratch_b_per_draw": [S(n, "scratch_b", "fast", d) for d in d6],
                 "fastlong_per_draw": [S(n, "scratch", "fastlong", d) for d in d3]}
    out["R1"] = r1

    # R2
    DD = [G[WIDER][d] - G[SMALL][d] for d in d6]
    st = stats(DD)
    m, h = st["m"], st["h"]
    if m - h > 0 and m >= FLOOR:
        word = "worth more with the wider network"
    elif m + h < 0 and m <= -FLOOR:
        word = "worth less with the wider network"
    else:
        word = "no change of the gain shown"
    first = word
    ediff = r6[WIDER]["E"] - r6[SMALL]["E"]
    if word != "no change of the gain shown" and abs(ediff) >= 0.5 * abs(m):
        word = "the gain changes with the size, and so does what twice the steps give training from scratch: not told apart"
    r2 = {"DD": st, "word_before_R6": first, "word": word, "E_wider_minus_E_small": ediff, "half_of_abs_m": 0.5 * abs(m),
          "could_tell": max(h, FLOOR), "a_point_or_more_excluded": abs(m) + h < FLOOR,
          "draws_0_2": stats(DD[:3]), "draws_3_5": stats(DD[3:])}
    r2["by_start"] = {a: stats([(S(WIDER, a, "fast", d) - Scr(WIDER, "fast", d)) - (S(SMALL, a, "fast", d) - Scr(SMALL, "fast", d)) for d in d6]) for a in PROJECT}
    r2["by_initialisation"] = {a: stats([(P(WIDER, "fast", d) - S(WIDER, a, "fast", d)) - (P(SMALL, "fast", d) - S(SMALL, a, "fast", d)) for d in d6]) for a in SCRATCH}
    gs = {n: [P(n, "slow", d) - Scr(n, "slow", d) for d in d3] for n in NETS}
    r2["slow"] = {"DD": stats([gs[WIDER][d] - gs[SMALL][d] for d in d3]), "G_small": stats(gs[SMALL]), "G_wider": stats(gs[WIDER]),
                  "sentence": "AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003"}
    out["R2"] = r2

    # R3
    r3 = {}
    for n in NETS:
        for v in ("fast", "slow"):
            for kind, (first_set, second_set) in (("project", ("U", "N")), ("curves", ("C1", "C2"))):
                spans = [("draws 0-2", d3)]
                if kind == "project" and v == "fast":
                    spans.append(("draws 0-5", d6))
                for label, ds in spans:
                    x = [mean(S(n, a, v, d) for a in SETS[second_set]) - mean(S(n, a, v, d) for a in SETS[first_set]) for d in ds]
                    st = stats(x)
                    by_seed = [mean(S(n, f"{second_set}_s{s}", v, d) - S(n, f"{first_set}_s{s}", v, d) for d in ds) for s in (0, 1)]
                    excl = st["lo"] > 0 or st["hi"] < 0
                    one_sign = (by_seed[0] > 0 and by_seed[1] > 0) or (by_seed[0] < 0 and by_seed[1] < 0)
                    differ = excl and abs(st["m"]) >= FLOOR and one_sign
                    r3[f"{n}|{v}|{kind}|{label}"] = {"x": st, "by_seed": by_seed, "interval_excludes_zero": excl, "one_sign": one_sign,
                                                     "word": "the draws differ" if differ else "no difference shown between the draws",
                                                     "beside": max(st["h"], FLOOR)}
    out["R3"] = r3

    # R4
    r4 = {}
    for n in NETS:
        for v in ("fast", "slow"):
            m_set = {X: mean(S(n, a, v, d) for a in SETS[X] for d in d3) for X in SETS}
            w_p, w_c = m_set["N"] - m_set["U"], m_set["C2"] - m_set["C1"]
            across = {"U-C1": m_set["U"] - m_set["C1"], "U-C2": m_set["U"] - m_set["C2"], "N-C1": m_set["N"] - m_set["C1"], "N-C2": m_set["N"] - m_set["C2"]}
            D = mean(across.values())
            pc = stats([P(n, v, d) - C(n, v, d) for d in d3])
            hk = pc["h"]
            by_seed = []
            for s in (0, 1):
                ms = {X: mean(S(n, f"{X}_s{s}", v, d) for d in d3) for X in SETS}
                by_seed.append(mean([ms["U"] - ms["C1"], ms["U"] - ms["C2"], ms["N"] - ms["C1"], ms["N"] - ms["C2"]]))
            vals = list(across.values())
            c1 = all(x > 0 for x in vals) or all(x < 0 for x in vals)
            c2 = min(abs(x) for x in vals) > max(abs(w_p), abs(w_c))
            c3 = abs(D) >= FLOOR
            c4 = abs(D) > hk
            sign = 1 if D > 0 else -1
            c5 = all((x > 0) == (sign > 0) and x != 0 for x in by_seed)
            differ = c1 and c2 and c3 and c4 and c5
            if differ:
                word = "the kinds differ at that rate (this project's above)" if D > 0 else "the kinds differ at that rate (this project's below)"
            else:
                word = "no difference shown between the kinds at that rate"
            r4[f"{n}|{v}"] = {"m_set": m_set, "w_P": w_p, "w_C": w_c, "across": across, "D": D, "h_K": hk, "P_minus_C": pc,
                              "D_seed0": by_seed[0], "D_seed1": by_seed[1], "conditions": [c1, c2, c3, c4, c5], "word": word,
                              "sign": sign if differ else 0, "beside": max(abs(w_p), abs(w_c), hk, FLOOR)}
        f, s_ = r4[f"{n}|fast"], r4[f"{n}|slow"]
        if f["sign"] != 0 and s_["sign"] != 0 and f["sign"] == s_["sign"]:
            after = "the kinds differ"
        elif (f["sign"] != 0) != (s_["sign"] != 0):
            after = "it depends on the rate"
        elif f["sign"] == 0 and s_["sign"] == 0:
            after = "no difference shown between the kinds"
        else:
            after = "(both rates give the word, with opposite signs: the rule names no word)"
        r4[f"{n}|after five labels"] = {"word": after, "D_fast": f["D"], "D_slow": s_["D"]}
    for v in ("fast", "slow"):
        y = stats([(P(WIDER, v, d) - C(WIDER, v, d)) - (P(SMALL, v, d) - C(SMALL, v, d)) for d in d3])
        inside = [abs(r4[f"{n}|{v}"][w]) for n in NETS for w in ("w_P", "w_C")]
        excl = y["lo"] > 0 or y["hi"] < 0
        ok = abs(y["m"]) >= FLOOR and excl and all(abs(y["m"]) > w for w in inside)
        if ok:
            word = f"the difference between the kinds is {'larger' if y['m'] > 0 else 'smaller'} with the wider network at that rate"
        else:
            word = "no change of the difference between the kinds shown with the wider network at that rate"
        r4[f"sizes|{v}"] = {"y": y, "inside": inside, "word": word, "beside": max([y["h"], FLOOR] + inside),
                            "D_wider_minus_D_small_from_the_Ds": r4[f"{WIDER}|{v}"]["D"] - r4[f"{SMALL}|{v}"]["D"]}
    out["R4"] = r4
    return out


def r5(zeros):
    out = {}

    def Z(n, a, which, leave=None):
        xs = zeros[(n, a)].readings[which]
        if leave is not None:
            xs = [x for i, x in enumerate(xs) if i != leave]
        return mean(xs)

    for n in NETS:
        gaps = {}
        for which in ("own", "train140"):
            gaps[which] = min(Z(n, a, which) for a in PROJECT) - max(Z(n, a, which) for a in CURVES)
        apart = all(g >= FLOOR for g in gaps.values())
        loo = [min(Z(n, a, "own", k) for a in PROJECT) - max(Z(n, a, "own", k) for a in CURVES) for k in range(10)]
        loo2 = [min(Z(n, a, "train140", k) for a in PROJECT) - max(Z(n, a, "train140", k) for a in CURVES) for k in range(10)]
        out[n] = {"gap": gaps, "word": "stands apart from random curves with no label at that size" if apart
                  else "not shown to stand apart from random curves with no label at that size",
                  "gap_without_one_eye_own": [min(loo), max(loo)], "gap_without_one_eye_train140": [min(loo2), max(loo2)],
                  "scores_own": {a: Z(n, a, "own") for a in PROJECT + CURVES},
                  "scores_train140": {a: Z(n, a, "train140") for a in PROJECT + CURVES},
                  "thresholds_own": {a: zeros[(n, a)].r["threshold"] for a in PROJECT + CURVES},
                  "thresholds_train140": {a: zeros[(n, a)].r["reading_2"]["threshold"] for a in PROJECT + CURVES},
                  "best_of_103": {a: zeros[(n, a)].s("best") for a in PROJECT + CURVES}}
    size = {}
    for which in ("own", "train140"):
        size[which] = stats([Z(WIDER, a, which) - Z(SMALL, a, which) for a in PROJECT])
    ok = all(abs(st["m"]) >= FLOOR and (st["lo"] > 0 or st["hi"] < 0) for st in size.values()) and (size["own"]["m"] > 0) == (size["train140"]["m"] > 0)
    if ok:
        word = "scores higher with no label" if size["own"]["m"] > 0 else "scores lower with no label"
    else:
        word = "no change with size shown with no label"
    out["size"] = {"stats": size, "word": word}
    return out


def words_of(res):
    """The words of one reading, by a fixed name each; for R6 the outcome, not the sentence with its number."""
    w = {}
    for n in NETS:
        w[f"R6|{n}"] = "trained out" if res["R6"][n]["trained_out"] else "not trained out"
        w[f"R1|{n}"] = res["R1"][n]["word"]
    w["R2"] = res["R2"]["word"]
    for k, v in res["R3"].items():
        w[f"R3|{k}"] = v["word"]
    for k, v in res["R4"].items():
        w[f"R4|{k}"] = v["word"]
    return w


NO_WORD = {"no gain or cost shown", "no change of the gain shown", "no difference shown between the draws",
           "no difference shown between the kinds at that rate", "no difference shown between the kinds",
           "no change of the difference between the kinds shown with the wider network at that rate", "not trained out"}


def main():
    cells, pres, zeros, problems = load()
    res = {"own": rules(cells, zeros, "own", None), "wide": rules(cells, zeros, "wide", None), "best": rules(cells, zeros, "best", None)}
    loo = [rules(cells, zeros, "own", k) for k in range(10)]
    main_words = words_of(res["own"])
    marks = {}
    for key, word in main_words.items():
        m = []
        if words_of(res["wide"])[key] != word:
            m.append("OTHER WORD ON THE WIDER GRID")
        if words_of(res["best"])[key] != word:
            m.append("OTHER WORD AT EACH RUN'S BEST THRESHOLD")
        others = [words_of(l)[key] for l in loo]
        n_other = sum(1 for o in others if o != word)
        if word in NO_WORD:
            if any(o not in NO_WORD for o in others):
                m.append("NEAR")
        else:
            if n_other:
                m.append("THIN")
        marks[key] = {"word": word, "marks": m, "word_wide": words_of(res["wide"])[key], "word_best": words_of(res["best"])[key],
                      "words_without_one_eye": others, "readings_without_one_eye_that_give_another_word": n_other}
    out = {"records": {"cells": len(cells), "pre": len(pres), "zero": len(zeros)}, "problems": problems, "rules": res["own"],
           "rules_wide": res["wide"], "rules_best": res["best"], "rules_without_one_eye": loo, "R5": r5(zeros), "marks": marks}

    # what is printed for every cell
    per_cell = {}
    for key, c in sorted(cells.items()):
        r = c.r
        per_cell["|".join(map(str, key))] = {
            "S": c.s("own"), "S_wide": c.s("wide"), "S_best": c.s("best"), "threshold": c.thr_own, "threshold_wide": c.thr_wide,
            "best_threshold": c.thr[c.best_i], "loses_to_its_threshold": c.s("best") - c.s("own"),
            "loss_last": r["loss_last"], "loss_first": r["loss_first"], "ceiling": r["output_check"]["ceiling"],
            "saturated_at_one": r["output_check"]["saturated_at_one"], "loss_not_finite": r["loss_not_finite"],
            "labelled_share_trained": c.labelled_share_trained, "share_marked": r["summary"]["pred_fraction"]["mean"],
            "label_share_scored": r["summary"]["label_fraction"]["mean"], "made_again": (r.get("made_again") or {}).get("equal") if isinstance(r.get("made_again"), dict) else r.get("made_again"),
            "diff_own": c.diff_own, "seed": r["seed"], "lr": r["lr"], "steps": r["steps"], "wall_s": r["wall_s"],
            "per_eye": c.readings["own"],
        }
    out["cells"] = per_cell

    def S(n, a, v, d):
        return cells[(n, a, v, d)].s("own")

    apart = {}
    for n in NETS:
        for v, ds in (("fast", [0, 1, 2, 3, 4, 5]), ("slow", [0, 1, 2]), ("fast, draws 0-2", [0, 1, 2])):
            vv = v.split(",")[0]
            x = [S(n, "scratch", vv, d) - S(n, "scratch_b", vv, d) for d in ds]
            apart[f"{n}|{v}"] = {"rms": math.sqrt(mean(t * t for t in x)), "per_draw": x, "mean": mean(x)}
    out["initialisations_apart"] = apart
    seeds = {}
    for n in NETS:
        for v in ("fast", "slow"):
            for X in SETS:
                for label, ds in (("draws 0-2", [0, 1, 2]), ("draws 0-5", [0, 1, 2, 3, 4, 5])):
                    if label == "draws 0-5" and not (v == "fast" and X in ("U", "N")):
                        continue
                    x = [S(n, f"{X}_s0", v, d) - S(n, f"{X}_s1", v, d) for d in ds]
                    seeds[f"{n}|{v}|{X}|{label}"] = {"rms": math.sqrt(mean(t * t for t in x)), "per_draw": x}
    out["seeds_apart"] = seeds
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    print(f"records: {len(cells)} cells, {len(pres)} pre-trainings, {len(zeros)} readings with no label; problems: {len(problems)}")
    for p in problems:
        print("  PROBLEM", p)


if __name__ == "__main__":
    main()
