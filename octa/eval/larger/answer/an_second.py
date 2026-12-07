"""E35, the answer stage: THE SECOND COMPUTATION, by separate code.

    /opt/vev/bin/python -I -B an_second.py            (writes second.json and second.md beside itself)

Written from the words of the addendum (sections 4 and 10) BEFORE the table maker of the build (code/lg_tables.py) was
read, and before any table or score of the experiment was seen. It imports nothing of the build's code and nothing of
the harness: it reads the plan block of the addendum and the records as plain JSON and uses the standard library alone
(no numpy; sums by math.fsum).

What it computes is every number that a rule of section 4 reads:

    S(n, a, v, d)   mean Dice over the ten validation eyes at the threshold of the harness's rule on its own grid
    Scr, P, C       the means over scratch and scratch_b, over the four project starts, over the four curve starts
    m, s, h         over the draws of the labelled images: mean, standard deviation (n - 1), t s / root n
    R1  G(n, d), its word, G2(n)             R2  DD(d), its word, with what is printed beside it
    R3  two draws of one set                 R4  the kinds, per size and rate; after five labels; D(wider) - D(small)
    R5  no label                             R6  E(n)
    the marks THIN, NEAR, OTHER WORD ON THE WIDER GRID, OTHER WORD AT EACH RUN'S BEST THRESHOLD (section 10, 8 and 9)
    what is printed for every cell (values, initialisations apart, seeds apart, thresholds, end loss, shares, ceilings)

Every rule is ONE function of a 'reading' (a way to get the score of a cell), so that the same function gives the word
on the harness's grid, on the wider grid, at each run's best threshold and without each validation eye in turn.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

EVAL = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval")
BUILD = EVAL / "larger" / "build"
HERE = Path(__file__).resolve().parent
ADDENDUM_SHA = "57f770944a18e30c2d8f92f94cb9c12a718804e15a4ca3db566fe05d07c2c927"

# ---- what section 4 fixes (typed here from the text of the addendum, then held against its plan block below)
T = {6: 2.571, 5: 2.776, 4: 3.182, 3: 4.303}
FLOOR = 0.010
TRAINED_OUT = 0.005
SMALL, WIDER = "unet", "unet_w32"
SCRATCH2 = ["scratch", "scratch_b"]
PROJECT = ["U_s0", "U_s1", "N_s0", "N_s1"]
CURVES = ["C1_s0", "C1_s1", "C2_s0", "C2_s1"]
SIX, THREE, NEW3 = [0, 1, 2, 3, 4, 5], [0, 1, 2], [3, 4, 5]
EYES = [str(x) for x in range(10441, 10451)]

W_GAIN = "gain"
W_COST = "cost"
W_NO_GAIN = "no gain or cost shown"
W_CLOSE = "a gain over training from scratch at the same steps that twice the steps close"
W_MORE = "worth more with the wider network"
W_LESS = "worth less with the wider network"
W_NO_CHANGE = "no change of the gain shown"
W_NOT_APART = "the gain changes with the size, and so does what twice the steps give training from scratch: not told apart"
W_DRAWS = "the draws differ"
W_NO_DRAWS = "no difference shown between the draws"
W_KINDS_ABOVE = "the kinds differ at that rate (this project's above)"
W_KINDS_BELOW = "the kinds differ at that rate (this project's below)"
W_NO_KINDS = "no difference shown between the kinds at that rate"
W5_ABOVE = "the kinds differ (this project's above)"
W5_BELOW = "the kinds differ (this project's below)"
W5_RATE = "it depends on the rate"
W5_NONE = "no difference shown between the kinds"
W_LARGER = "the difference between the kinds is larger with the wider network at that rate"
W_SMALLER = "the difference between the kinds is smaller with the wider network at that rate"
W_NO_SIZE = "no change of the difference between the kinds shown with the wider network at that rate"
W_APART = "stands apart from random curves with no label at that size"
W_NOT_SHOWN_APART = "not shown to stand apart from random curves with no label at that size"
W_HIGHER = "scores higher with no label"
W_LOWER = "scores lower with no label"
W_NO_Z = "no change with size shown with no label"
W_OUT = "trained out to within half a point"
W_MOVES = "AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E"
NO_WORD = {W_NO_GAIN, W_NO_CHANGE, W_NO_DRAWS, W_NO_KINDS, W5_NONE, W_NO_SIZE, W_MOVES}  # the outcome a rule calls 'otherwise'


def mean(xs: list[float]) -> float:
    return math.fsum(xs) / len(xs)


def msh(xs: list[float]) -> dict:
    """mean m, standard deviation s (n - 1), half width h = t s / root n, with the t of the addendum."""
    n = len(xs)
    m = mean(xs)
    s = math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (n - 1))
    h = T[n] * s / math.sqrt(n)
    return dict(n=n, t=T[n], m=m, s=s, h=h, lo=m - h, hi=m + h, values=list(xs))


def rms(xs: list[float]) -> float:
    return math.sqrt(math.fsum(x * x for x in xs) / len(xs))


# ---------------------------------------------------------------- the records
def load() -> tuple[dict, dict, dict, dict]:
    text = (BUILD / "addendum.md").read_text()
    assert hashlib.sha256(text.encode()).hexdigest() == ADDENDUM_SHA, "another addendum"
    plan = json.loads(re.search(r"<!-- PLAN-JSON-BEGIN -->\s*```json\s*(.*?)```\s*<!-- PLAN-JSON-END -->", text, re.S).group(1))
    rd = plan["reading"]
    assert {int(k): v for k, v in rd["t"].items()} == T and rd["floor"] == FLOOR and rd["trained_out_below"] == TRAINED_OUT
    assert (rd["small"], rd["wider"]) == (SMALL, WIDER) and rd["scratch_starts"] == SCRATCH2 and rd["project_starts"] == PROJECT
    assert rd["curve_starts"] == CURVES and rd["q1_draws"] == SIX and rd["q2_draws"] == THREE and plan["scored_ids"]["octa500_3m"] == EYES
    cells, zero, pre = {}, {}, {}
    for path in sorted((BUILD / "runs").glob("*.json")):
        r = json.loads(path.read_text())
        assert r["addendum_sha256"] == ADDENDUM_SHA, path.name
        assert [str(x["sid"]) for x in r["per_image"]] == EYES, path.name
        stem = path.name[:-5]
        if stem.startswith("larger__zero__"):
            zero[(r["net"], r["init"])] = r
        elif stem.startswith("larger__pre"):
            pre[stem] = r
        else:
            init = stem.split("__")[-1]  # the start stands in the name; 'init' of the record is the harness's word
            key = (r["net"], init, r["variant"], r["draw"])
            assert key not in cells and stem == f"larger__{r['variant']}__octa500_3m__{r['net']}__k5__d{r['draw']}__{init}", stem
            cells[key] = r
    return plan, cells, zero, pre


def dice_from_counts(c: dict, i_thr: int) -> list[float]:
    out = []
    for e in c["scored"]:
        den = e["marked"][i_thr] + e["labelled"]
        out.append(2.0 * e["both"][i_thr] / den if den else float("nan"))
    return out


class Reading:
    """One way to read the score of a cell: 'own' (the harness's grid, the reading of the rules), 'wider' (the wider
    grid), 'best' (the best of the 103 kept thresholds on the ten validation eyes: a bound, section 10 point 8), and
    'own' without one validation eye (leave = its index 0 to 9)."""

    def __init__(self, cells: dict, zero: dict, how: str = "own", leave: int | None = None) -> None:
        self.cells, self.zero, self.how, self.leave = cells, zero, how, leave
        self.cache: dict = {}

    def _avg(self, per_eye: list[float]) -> float:
        if self.leave is None:
            return mean(per_eye)
        return mean([x for i, x in enumerate(per_eye) if i != self.leave])

    def S(self, n: str, a: str, v: str, d: int) -> float:
        key = (n, a, v, d)
        if key not in self.cache:
            r = self.cells[key]
            if self.how == "own":
                val = self._avg([x["dice"] for x in r["per_image"]])
            elif self.how == "wider":
                val = self._avg([x["dice"] for x in r["wider_grid"]["per_image"]])
            elif self.how == "best":
                val = max(self._avg(dice_from_counts(r["counts"], i)) for i in range(len(r["counts"]["thresholds"])))
            else:
                raise ValueError(self.how)
            self.cache[key] = val
        return self.cache[key]

    def Z(self, n: str, a: str, reading: int) -> float:
        r = self.zero[(n, a)]
        rows = r["per_image"] if reading == 1 else r["reading_2"]["per_image"]
        return self._avg([x["dice"] for x in rows])

    def Scr(self, n: str, v: str, d: int) -> float:
        return mean([self.S(n, a, v, d) for a in SCRATCH2])

    def P(self, n: str, v: str, d: int) -> float:
        return mean([self.S(n, a, v, d) for a in PROJECT])

    def C(self, n: str, v: str, d: int) -> float:
        return mean([self.S(n, a, v, d) for a in CURVES])


# ---------------------------------------------------------------- the rules, each a function of a reading
def r6(q: Reading, n: str) -> dict:
    per = [q.S(n, "scratch", "fastlong", d) - q.S(n, "scratch", "fast", d) for d in THREE]
    e = mean(per)
    return dict(E=e, per_draw=per, word=W_OUT if abs(e) < TRAINED_OUT else W_MOVES, trained_out=abs(e) < TRAINED_OUT)


def r1(q: Reading, n: str) -> dict:
    g = [q.P(n, "fast", d) - q.Scr(n, "fast", d) for d in SIX]
    st = msh(g)
    if st["lo"] > 0 and st["m"] >= FLOOR:
        base = W_GAIN
    elif st["hi"] < 0 and st["m"] <= -FLOOR:
        base = W_COST
    else:
        base = W_NO_GAIN
    g2_per = [q.P(n, "fast", d) - q.S(n, "scratch", "fastlong", d) for d in THREE]
    g2 = mean(g2_per)
    word = W_CLOSE if (base == W_GAIN and g2 < FLOOR) else base
    e = r6(q, n)
    return dict(G=st, base_word=base, word=word, G2=g2, G2_per_draw=g2_per, carries=None if e["trained_out"] else W_MOVES, E=e["E"])


def r2(q: Reading) -> dict:
    gw = [q.P(WIDER, "fast", d) - q.Scr(WIDER, "fast", d) for d in SIX]
    gs = [q.P(SMALL, "fast", d) - q.Scr(SMALL, "fast", d) for d in SIX]
    dd = [a - b for a, b in zip(gw, gs)]
    st = msh(dd)
    if st["lo"] > 0 and st["m"] >= FLOOR:
        base = W_MORE
    elif st["hi"] < 0 and st["m"] <= -FLOOR:
        base = W_LESS
    else:
        base = W_NO_CHANGE
    ew, es = r6(q, WIDER)["E"], r6(q, SMALL)["E"]
    word = W_NOT_APART if (base in (W_MORE, W_LESS) and abs(ew - es) >= 0.5 * abs(st["m"])) else base
    return dict(DD=st, base_word=base, word=word, E_wider=ew, E_small=es, E_difference=ew - es, half_of_abs_m=0.5 * abs(st["m"]),
                could_tell=max(st["h"], FLOOR), a_point_or_more_excluded=(abs(st["m"]) + st["h"] < FLOOR))


def r2_beside(q: Reading) -> dict:
    def dd(draws: list[int], v: str = "fast", pro: list[str] = PROJECT, scr: list[str] = SCRATCH2) -> dict:
        out = []
        for d in draws:
            g = {}
            for n in (WIDER, SMALL):
                g[n] = mean([q.S(n, a, v, d) for a in pro]) - mean([q.S(n, a, v, d) for a in scr])
            out.append(g[WIDER] - g[SMALL])
        return msh(out)

    return dict(draws_0_to_2=dd(THREE), draws_3_to_5=dd(NEW3), by_start={a: dd(SIX, pro=[a]) for a in PROJECT},
                by_initialisation={a: dd(SIX, scr=[a]) for a in SCRATCH2}, slow_draws_0_to_2=dd(THREE, v="slow"))


def r3(q: Reading, kind: str, n: str, v: str, draws: list[int]) -> dict:
    first, second = ("U", "N") if kind == "project" else ("C1", "C2")
    x = [mean([q.S(n, f"{second}_s{s}", v, d) for s in (0, 1)]) - mean([q.S(n, f"{first}_s{s}", v, d) for s in (0, 1)]) for d in draws]
    st = msh(x)
    by_seed = [mean([q.S(n, f"{second}_s{s}", v, d) - q.S(n, f"{first}_s{s}", v, d) for d in draws]) for s in (0, 1)]
    one_sign = (by_seed[0] > 0 and by_seed[1] > 0) or (by_seed[0] < 0 and by_seed[1] < 0)
    excludes = st["lo"] > 0 or st["hi"] < 0
    word = W_DRAWS if (excludes and abs(st["m"]) >= FLOOR and one_sign) else W_NO_DRAWS
    return dict(x=st, by_seed=by_seed, one_sign=one_sign, excludes_zero=excludes, word=word, beside=max(st["h"], FLOOR))


def r4(q: Reading, n: str, v: str) -> dict:
    def m_set(x: str, seeds: tuple = (0, 1)) -> float:
        return mean([q.S(n, f"{x}_s{s}", v, d) for s in seeds for d in THREE])

    mU, mN, mC1, mC2 = (m_set(x) for x in ("U", "N", "C1", "C2"))
    w_p, w_c = mN - mU, mC2 - mC1
    across = {"U-C1": mU - mC1, "U-C2": mU - mC2, "N-C1": mN - mC1, "N-C2": mN - mC2}
    dd = mean(list(across.values()))
    pc = msh([q.P(n, v, d) - q.C(n, v, d) for d in THREE])
    d_seed = [mean([m_set("U", (s,)), m_set("N", (s,))]) - mean([m_set("C1", (s,)), m_set("C2", (s,))]) for s in (0, 1)]
    vals = list(across.values())
    c1 = all(x > 0 for x in vals) or all(x < 0 for x in vals)
    c2 = min(abs(x) for x in vals) > max(abs(w_p), abs(w_c))
    c3 = abs(dd) >= FLOOR
    c4 = abs(dd) > pc["h"]
    c5 = (dd > 0 and d_seed[0] > 0 and d_seed[1] > 0) or (dd < 0 and d_seed[0] < 0 and d_seed[1] < 0)
    differ = c1 and c2 and c3 and c4 and c5
    word = (W_KINDS_ABOVE if dd > 0 else W_KINDS_BELOW) if differ else W_NO_KINDS
    return dict(m=dict(U=mU, N=mN, C1=mC1, C2=mC2), w_P=w_p, w_C=w_c, across=across, D=dd, P_minus_C=pc, h_K=pc["h"], D_seed0=d_seed[0], D_seed1=d_seed[1],
                conditions={"1": c1, "2": c2, "3": c3, "4": c4, "5": c5}, word=word, beside=max(abs(w_p), abs(w_c), pc["h"], FLOOR))


def r4_five(q: Reading, n: str) -> dict:
    f, s = r4(q, n, "fast"), r4(q, n, "slow")
    wf, ws = f["word"], s["word"]
    if wf != W_NO_KINDS and wf == ws:
        word = W5_ABOVE if wf == W_KINDS_ABOVE else W5_BELOW
    elif wf != W_NO_KINDS or ws != W_NO_KINDS:
        word = W5_RATE  # one rate gives the word (or the two give it with two signs)
    else:
        word = W5_NONE
    return dict(word=word, D_fast=f["D"], D_slow=s["D"], word_fast=wf, word_slow=ws)


def r4_size(q: Reading, v: str) -> dict:
    x = msh([(q.P(WIDER, v, d) - q.C(WIDER, v, d)) - (q.P(SMALL, v, d) - q.C(SMALL, v, d)) for d in THREE])
    w, s = r4(q, WIDER, v), r4(q, SMALL, v)
    inside = {"w_P wider": w["w_P"], "w_C wider": w["w_C"], "w_P small": s["w_P"], "w_C small": s["w_C"]}
    largest_inside = max(abs(y) for y in inside.values())
    excludes = x["lo"] > 0 or x["hi"] < 0
    if abs(x["m"]) >= FLOOR and excludes and abs(x["m"]) > largest_inside:
        word = W_LARGER if x["m"] > 0 else W_SMALLER
    else:
        word = W_NO_SIZE
    return dict(x=x, D_wider=w["D"], D_small=s["D"], inside=inside, word=word, beside=max(x["h"], FLOOR, largest_inside))


def r5(q: Reading, n: str) -> dict:
    out = {}
    for reading in (1, 2):
        pro = {a: q.Z(n, a, reading) for a in PROJECT}
        cur = {a: q.Z(n, a, reading) for a in CURVES}
        out[f"reading_{reading}"] = dict(project=pro, curves=cur, lowest_project=min(pro.values()), highest_curves=max(cur.values()), gap=min(pro.values()) - max(cur.values()))
    apart = all(out[f"reading_{k}"]["gap"] >= FLOOR for k in (1, 2))
    out["word"] = W_APART if apart else W_NOT_SHOWN_APART
    return out


def r5_size(q: Reading) -> dict:
    out = {}
    for reading in (1, 2):
        out[f"reading_{reading}"] = msh([q.Z(WIDER, a, reading) - q.Z(SMALL, a, reading) for a in PROJECT])
    a, b = out["reading_1"], out["reading_2"]
    ok = all(abs(x["m"]) >= FLOOR and (x["lo"] > 0 or x["hi"] < 0) for x in (a, b)) and (a["m"] > 0) == (b["m"] > 0)
    out["word"] = (W_HIGHER if a["m"] > 0 else W_LOWER) if ok else W_NO_Z
    return out


def all_words(q: Reading) -> dict:
    """Every word of R1, R2, R3, R4 and R6 under one reading (the marks compare these)."""
    w = {}
    for n in (SMALL, WIDER):
        w[f"R1 {n}"] = r1(q, n)["word"]
        w[f"R6 {n}"] = r6(q, n)["word"]
        for kind in ("project", "curves"):
            for v in ("fast", "slow"):
                w[f"R3 {kind} {n} {v} draws 0-2"] = r3(q, kind, n, v, THREE)["word"]
        w[f"R3 project {n} fast draws 0-5"] = r3(q, "project", n, "fast", SIX)["word"]
        for v in ("fast", "slow"):
            w[f"R4 {n} {v}"] = r4(q, n, v)["word"]
        w[f"R4 {n} after five labels"] = r4_five(q, n)["word"]
    w["R2"] = r2(q)["word"]
    w["R2 before the replacement"] = r2(q)["base_word"]
    for v in ("fast", "slow"):
        w[f"R4 size {v}"] = r4_size(q, v)["word"]
    return w


def marks(cells: dict, zero: dict) -> dict:
    own = all_words(Reading(cells, zero))
    wider = all_words(Reading(cells, zero, "wider"))
    best = all_words(Reading(cells, zero, "best"))
    loo = [all_words(Reading(cells, zero, "own", leave=i)) for i in range(10)]
    out = {}
    for k, word in own.items():
        without = [x[k] for x in loo]
        m = []
        if wider[k] != word:
            m.append("OTHER WORD ON THE WIDER GRID")
        if best[k] != word:
            m.append("OTHER WORD AT EACH RUN'S BEST THRESHOLD")
        if word not in NO_WORD and any(x != word for x in without):
            m.append("THIN")
        if word in NO_WORD and any(x not in NO_WORD for x in without):
            m.append("NEAR")
        out[k] = dict(word=word, marks=m, on_the_wider_grid=wider[k], at_each_runs_best_threshold=best[k],
                      without_one_eye=without, readings_without_one_eye_that_give_this_word=sum(x == word for x in without))
    return out


def numbers_under(q: Reading) -> dict:
    """The numbers that a word rests on, under one reading (so that a mark can be seen as numbers)."""
    out: dict = {}
    for n in (SMALL, WIDER):
        a, e = r1(q, n), r6(q, n)
        out[f"R6 {n}"] = dict(E=e["E"], word=e["word"])
        out[f"R1 {n}"] = dict(m=a["G"]["m"], lo=a["G"]["lo"], hi=a["G"]["hi"], G2=a["G2"], word=a["word"])
        for kind in ("project", "curves"):
            for v in ("fast", "slow"):
                x = r3(q, kind, n, v, THREE)
                out[f"R3 {kind} {n} {v} draws 0-2"] = dict(m=x["x"]["m"], h=x["x"]["h"], word=x["word"])
        x = r3(q, "project", n, "fast", SIX)
        out[f"R3 project {n} fast draws 0-5"] = dict(m=x["x"]["m"], h=x["x"]["h"], word=x["word"])
        for v in ("fast", "slow"):
            x = r4(q, n, v)
            out[f"R4 {n} {v}"] = dict(D=x["D"], h_K=x["h_K"], smallest_across=min(abs(y) for y in x["across"].values()), largest_inside=max(abs(x["w_P"]), abs(x["w_C"])),
                                      D_seed0=x["D_seed0"], D_seed1=x["D_seed1"], word=x["word"])
    b = r2(q)
    out["R2"] = dict(m=b["DD"]["m"], lo=b["DD"]["lo"], hi=b["DD"]["hi"], E_difference=b["E_difference"], half_of_abs_m=b["half_of_abs_m"], base_word=b["base_word"], word=b["word"])
    for v in ("fast", "slow"):
        x = r4_size(q, v)
        out[f"R4 size {v}"] = dict(m=x["x"]["m"], h=x["x"]["h"], word=x["word"])
    return out


# ---------------------------------------------------------------- what is printed for every cell
def per_cell(cells: dict) -> dict:
    out = {}
    for (n, a, v, d), r in sorted(cells.items()):
        own = [x["dice"] for x in r["per_image"]]
        c = r["counts"]
        i_thr = min(range(len(c["thresholds"])), key=lambda i: abs(c["thresholds"][i] - r["threshold"]))
        again = dice_from_counts(c, i_thr)
        by_thr = [mean(dice_from_counts(c, i)) for i in range(len(c["thresholds"]))]
        i_best = max(range(len(by_thr)), key=lambda i: by_thr[i])
        trained = c["trained"]
        out[f"{n}|{a}|{v}|{d}"] = dict(
            S=mean(own), S_summary=r["summary"]["dice"]["mean"], S_from_counts=mean(again),
            largest_difference_counts_to_record=max(abs(x - y) for x, y in zip(own, again)),
            S_wider_grid=mean([x["dice"] for x in r["wider_grid"]["per_image"]]), threshold=r["threshold"], threshold_wider_grid=r["wider_grid"]["threshold"],
            best_threshold=c["thresholds"][i_best], S_best=by_thr[i_best], loses_to_its_threshold=by_thr[i_best] - mean(own),
            loss_end_mean_last_50=mean(r["losses"][-50:]), loss_last_step=r["losses"][-1], loss_first_step=r["losses"][0],
            loss_last_of_the_record=r["loss_last"], steps=r["steps"], lr=r["lr"], loss_not_finite=r["loss_not_finite"], wall_s=r.get("wall_s"), s_per_step=r.get("s_per_step"),
            labelled_share_of_the_five=mean([e["labelled"] / e["pixels"] for e in trained]),
            marked_share_of_the_five=mean([e["marked"][i_thr] / e["pixels"] for e in trained]),
            labelled_share_of_the_ten=mean([e["labelled"] / e["pixels"] for e in c["scored"]]),
            marked_share_of_the_ten=mean([e["marked"][i_thr] / e["pixels"] for e in c["scored"]]),
            ceiling=r["output_check"]["ceiling"], made_again=(None if r.get("made_again") is None else bool(r["made_again"].get("found") and r["made_again"].get("equal"))),
            per_eye=own)
    return out


def apart(cells: dict) -> dict:
    q = Reading(cells, {})
    out = {"two_initialisations": {}, "two_seeds_of_a_pre_training": {}}
    for n in (SMALL, WIDER):
        for v, draws in (("fast", SIX), ("fast", THREE), ("slow", THREE)):
            x = [q.S(n, "scratch", v, d) - q.S(n, "scratch_b", v, d) for d in draws]
            out["two_initialisations"][f"{n} {v} draws {draws[0]}-{draws[-1]}"] = dict(rms=rms(x), mean=mean(x), values=x)
            for s in ("U", "N", "C1", "C2"):
                if s in ("C1", "C2") and draws == SIX:
                    continue
                y = [q.S(n, f"{s}_s0", v, d) - q.S(n, f"{s}_s1", v, d) for d in draws]
                out["two_seeds_of_a_pre_training"][f"{s} {n} {v} draws {draws[0]}-{draws[-1]}"] = dict(rms=rms(y), mean=mean(y), largest=max(abs(t) for t in y), values=y)
    return out


def main() -> int:
    plan, cells, zero, pre = load()
    q = Reading(cells, zero)
    res: dict = {"what": "E35, the second computation by separate code (an_second.py); validation part of OCTA-500, five labels", "addendum_sha256": ADDENDUM_SHA,
                 "this_code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "cells": len(cells), "readings_with_no_label": len(zero), "pre_trainings": len(pre)}
    # every cell the rules need is there
    need = [(n, a, "fast", d) for n in (SMALL, WIDER) for a in SCRATCH2 + PROJECT for d in SIX]
    need += [(n, a, v, d) for n in (SMALL, WIDER) for a in SCRATCH2 + PROJECT + CURVES for v in ("fast", "slow") for d in THREE]
    need += [(n, "scratch", "fastlong", d) for n in (SMALL, WIDER) for d in THREE]
    need = sorted(set(need))
    res["cells_the_rules_need"] = len(need)
    res["cells_missing"] = [list(k) for k in need if k not in cells]
    res["cells_no_rule_reads"] = [list(k) for k in sorted(cells) if k not in set(need)]

    res["S"] = {f"{n}|{a}|{v}|{d}": q.S(n, a, v, d) for (n, a, v, d) in need}
    res["Scr"] = {f"{n}|{v}|{d}": q.Scr(n, v, d) for n in (SMALL, WIDER) for v, dr in (("fast", SIX), ("slow", THREE)) for d in dr}
    res["P"] = {f"{n}|{v}|{d}": q.P(n, v, d) for n in (SMALL, WIDER) for v, dr in (("fast", SIX), ("slow", THREE)) for d in dr}
    res["C"] = {f"{n}|{v}|{d}": q.C(n, v, d) for n in (SMALL, WIDER) for v in ("fast", "slow") for d in THREE}
    res["R6"] = {n: r6(q, n) for n in (SMALL, WIDER)}
    res["R1"] = {n: r1(q, n) for n in (SMALL, WIDER)}
    for n in (SMALL, WIDER):
        res["R1"][n]["curves_gain_draws_0_to_2"] = msh([q.C(n, "fast", d) - q.Scr(n, "fast", d) for d in THREE])
        res["R1"][n]["project_gain_draws_0_to_2"] = msh([q.P(n, "fast", d) - q.Scr(n, "fast", d) for d in THREE])
        res["R1"][n]["project_gain_draws_3_to_5"] = msh([q.P(n, "fast", d) - q.Scr(n, "fast", d) for d in NEW3])
        res["R1"][n]["slow_described_only"] = dict(project=msh([q.P(n, "slow", d) - q.Scr(n, "slow", d) for d in THREE]),
                                                   curves=msh([q.C(n, "slow", d) - q.Scr(n, "slow", d) for d in THREE]),
                                                   sentence="AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003")
    res["R2"] = r2(q)
    res["R2"]["beside"] = r2_beside(q)
    res["R3"] = {}
    for n in (SMALL, WIDER):
        for kind in ("project", "curves"):
            for v in ("fast", "slow"):
                res["R3"][f"{kind} {n} {v} draws 0-2"] = r3(q, kind, n, v, THREE)
        res["R3"][f"project {n} fast draws 0-5"] = r3(q, "project", n, "fast", SIX)
    res["R4"] = {f"{n} {v}": r4(q, n, v) for n in (SMALL, WIDER) for v in ("fast", "slow")}
    res["R4_after_five_labels"] = {n: r4_five(q, n) for n in (SMALL, WIDER)}
    res["R4_size"] = {v: r4_size(q, v) for v in ("fast", "slow")}
    res["R5"] = {n: r5(q, n) for n in (SMALL, WIDER)}
    for n in (SMALL, WIDER):
        gaps = []
        for i in range(10):
            g = r5(Reading(cells, zero, "own", leave=i), n)["reading_1"]["gap"]
            gaps.append(g)
        res["R5"][n]["gap_at_own_thresholds_without_one_eye"] = dict(lowest=min(gaps), highest=max(gaps), values=gaps)
        res["R5"][n]["thresholds"] = {a: dict(own=zero[(n, a)]["threshold"], from_the_140=zero[(n, a)]["reading_2"]["threshold"]) for a in PROJECT + CURVES}
    res["R5_size"] = r5_size(q)
    res["marks"] = marks(cells, zero)
    res["numbers_under_other_readings"] = {"on the harness's grid (the reading)": numbers_under(q), "on the wider grid": numbers_under(Reading(cells, zero, "wider")),
                                           "at each run's best threshold": numbers_under(Reading(cells, zero, "best")),
                                           **{f"without {EYES[i]}": numbers_under(Reading(cells, zero, "own", leave=i)) for i in range(10)}}
    res["apart"] = apart(cells)
    res["per_cell"] = per_cell(cells)
    res["checks"] = dict(
        largest_difference_of_S_to_the_summary_of_the_record=max(abs(v["S"] - v["S_summary"]) for v in res["per_cell"].values()),
        largest_difference_of_an_eye_from_the_counts=max(v["largest_difference_counts_to_record"] for v in res["per_cell"].values()),
        ceilings=sorted(k for k, v in res["per_cell"].items() if v["ceiling"]),
        made_again_equal=sum(1 for v in res["per_cell"].values() if v["made_again"] is True), made_again_not_equal=sorted(k for k, v in res["per_cell"].items() if v["made_again"] is False))
    res["pre_trainings"] = {k: dict(net=r["net"], set=r["sim_set"], seed=r["seed"], loss_end_mean_last_50=mean(r["losses"][-50:]), threshold=r["threshold"], ceiling=r["output_check"]["ceiling"]) for k, r in sorted(pre.items())}
    (HERE / "second.json").write_text(json.dumps(res, indent=1))
    print(f"second computation: {len(cells)} cells, {len(zero)} readings with no label, {len(pre)} pre-trainings; cells the rules need {len(need)}, missing {len(res['cells_missing'])}; written {HERE / 'second.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
