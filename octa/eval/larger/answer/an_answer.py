"""E35, the answer stage: puts answer.md and tables.md together.

    /opt/vev/bin/python -I -B an_answer.py "<end of the stage, UTC>"

Every number of the tables and of the sentences is taken by code from second.json (the second computation), from
compare.json and compare_with_the_corrected_tables.json (the two computations held against each other), from
records_check.json and from the queue's own job log; none is typed. Where a sentence says 'all', 'none', 'in every
reading' or names a word, an assert below holds it against the numbers, so that the text cannot say what they do not.
The sentences themselves were written by the answer stage AFTER the numbers were seen; section 11 of the answer says so.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
S = json.loads((HERE / "second.json").read_text())
CMP = json.loads((HERE / "compare_with_the_builds_tables.json").read_text())
CMP_C = json.loads((HERE / "compare_with_the_corrected_tables.json").read_text())
REC = json.loads((HERE / "records_check.json").read_text())
JOBS = [json.loads(x) for x in (BUILD / "logs" / "queue_jobs.jsonl").read_text().splitlines()]
END = sys.argv[1] if len(sys.argv) > 1 else "(not ended)"

SM, WD = "unet", "unet_w32"
NAME = {SM: "small", WD: "wider"}
PROJECT = ["U_s0", "U_s1", "N_s0", "N_s1"]
CURVES = ["C1_s0", "C1_s1", "C2_s0", "C2_s1"]
RIDER = "five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters"
KINDS = "one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270"
NOLABEL = "the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size"
SLOW = "AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003"
T3 = 4.303


def p(x: float) -> str:
    return f"{x:+.4f}"


def u(x: float) -> str:
    return f"{x:.4f}"


def pl(xs: list[float]) -> str:
    return ", ".join(p(x) for x in xs)


def ul(xs: list[float]) -> str:
    return ", ".join(u(x) for x in xs)


def pt(x: float, d: int = 1) -> str:
    """Points of Dice (0.01), unsigned, for the plain-words paragraph."""
    return f"{abs(x) * 100:.{d}f}"


def cell(n: str, a: str, v: str, d: int) -> dict:
    return S["per_cell"][f"{n}|{a}|{v}|{d}"]


def sv(n: str, a: str, v: str, d: int) -> float:
    return S["S"][f"{n}|{a}|{v}|{d}"]


def msh3(xs: list[float]) -> tuple[float, float, float]:
    m = math.fsum(xs) / 3
    sd = math.sqrt(math.fsum((x - m) ** 2 for x in xs) / 2)
    return m, sd, T3 * sd / math.sqrt(3)


# ------------------------------------------------------------------ facts, each held against the numbers
R1, R2, R3, R4, R5, R6 = S["R1"], S["R2"], S["R3"], S["R4"], S["R5"], S["R6"]
NU = S["numbers_under_other_readings"]
OWN, WIDE, BEST = "on the harness's grid (the reading)", "on the wider grid", "at each run's best threshold"
LOO = [k for k in NU if k.startswith("without ")]
assert len(LOO) == 10
MARKS = S["marks"]

assert R1[SM]["word"] == "a gain over training from scratch at the same steps that twice the steps close" and R1[WD]["word"] == "gain"
assert R2["base_word"] == "worth more with the wider network" and R2["word"].startswith("the gain changes with the size")
assert all(x["word"] == "no difference shown between the draws" and abs(x["beside"] - 0.01) < 1e-15 for x in R3.values()) and len(R3) == 10
assert all(R4[f"{n} fast"]["word"] == "no difference shown between the kinds at that rate" and abs(R4[f"{n} fast"]["beside"] - 0.01) < 1e-15 for n in (SM, WD))
assert all(R4[f"{n} slow"]["word"] == "the kinds differ at that rate (this project's above)" for n in (SM, WD))
assert all(S["R4_after_five_labels"][n]["word"] == "it depends on the rate" for n in (SM, WD))
assert all(S["R4_size"][v]["word"].startswith("no change of the difference") and abs(S["R4_size"][v]["beside"] - 0.01) < 1e-15 for v in ("fast", "slow"))
assert all(R5[n]["word"] == "stands apart from random curves with no label at that size" for n in (SM, WD)) and S["R5_size"]["word"] == "no change with size shown with no label"
assert not R6[SM]["trained_out"] and not R6[WD]["trained_out"]
with_marks = {k: v["marks"] for k, v in MARKS.items() if v["marks"]}
assert with_marks == {"R2": ["OTHER WORD AT EACH RUN'S BEST THRESHOLD"]}, with_marks
assert all(v["on_the_wider_grid"] == v["word"] for v in MARKS.values())
assert all(v["readings_without_one_eye_that_give_this_word"] == 10 for v in MARKS.values())
other_at_best = {k: v["at_each_runs_best_threshold"] for k, v in MARKS.items() if v["at_each_runs_best_threshold"] != v["word"]}
assert other_at_best == {"R2": "worth more with the wider network"}, other_at_best
assert all(c["threshold"] == c["threshold_wider_grid"] for c in S["per_cell"].values())
assert all(not NU[k][f"R6 {n}"]["word"].startswith("trained out") for k in NU for n in (SM, WD))
assert CMP["numbers_compared"] == CMP["numbers_within_1e_12"] and CMP["words_compared"] == CMP["words_equal"] and len(CMP["flags_that_differ"]) == 2
assert sorted(x["path"] for x in CMP["flags_that_differ"]) == ["R6/unet/marks", "R6/unet_w32/marks"]
assert CMP_C["numbers_compared"] == CMP_C["numbers_within_1e_12"] and CMP_C["words_compared"] == CMP_C["words_equal"] and CMP_C["flags_compared"] == CMP_C["flags_equal"]
assert REC["problems"] == [] and REC["records_with_the_addendum_sha256"] == [190, 190] and REC["distinct_sets_of_code_hashes_in_the_records"] == 1
assert S["checks"]["ceilings"] == ["unet|scratch|slow|0"] and S["checks"]["made_again_equal"] == 42 and S["checks"]["made_again_not_equal"] == []

assert all([R4[f"{n} fast"]["conditions"][k] for k in "12345"] == [True, True, False, False, True] for n in (SM, WD))
assert all(all(R4[f"{n} slow"]["conditions"].values()) and all(x > 0 for x in R4[f"{n} slow"]["P_minus_C"]["values"]) and all(x > 0 for x in R4[f"{n} slow"]["across"].values()) for n in (SM, WD))
assert all(abs(S["R4_size"][v]["x"]["m"]) < 0.01 for v in ("fast", "slow"))
assert all(R1[n]["curves_gain_draws_0_to_2"]["m"] < R1[n]["project_gain_draws_0_to_2"]["m"] for n in (SM, WD))
TABLES_BUILD = json.loads((BUILD / "results.json").read_text())
TABLES_AGAIN = json.loads((HERE / "table_maker_again" / "results.json").read_text())


def leaves(x) -> list:  # noqa: ANN001
    if isinstance(x, dict):
        return [y for v in x.values() for y in leaves(v)]
    if isinstance(x, list):
        return [y for v in x for y in leaves(v)]
    return [x]


def differing(x, y, path: str = "") -> list[str]:  # noqa: ANN001
    if isinstance(x, dict) and isinstance(y, dict):
        return [d for k in sorted(set(x) | set(y)) for d in (differing(x[k], y[k], f"{path}/{k}") if k in x and k in y else [f"{path}/{k}"])]
    if isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        return [d for i, (a, b_) in enumerate(zip(x, y)) for d in differing(a, b_, f"{path}/{i}")]
    return [] if x == y else [path]


N_LEAVES = len(leaves(TABLES_BUILD))
N_FLOATS = sum(isinstance(v, float) for v in leaves(TABLES_BUILD))
assert sorted(differing(TABLES_BUILD, TABLES_AGAIN)) == ["/made_utc", "/table_maker"] and TABLES_BUILD["table_maker_sha256"] == TABLES_AGAIN["table_maker_sha256"]
assert CMP["leaves_of_the_tables"] == N_LEAVES
SEEDS = S["apart"]["two_seeds_of_a_pre_training"]
seed_rms = [SEEDS[f"{st} {n} {v} draws {'0-5' if (v == 'fast' and st in ('U', 'N')) else '0-2'}"]["rms"] for n in (SM, WD) for v in ("fast", "slow") for st in ("U", "N", "C1", "C2")]
w_p_max = max(abs(R4[f"{n} {v}"]["w_P"]) for n in (SM, WD) for v in ("fast", "slow"))
w_c_max = max(abs(R4[f"{n} {v}"]["w_C"]) for n in (SM, WD) for v in ("fast", "slow"))
share5 = sorted({c["labelled_share_of_the_five"] for c in S["per_cell"].values()})
ratio5 = sorted(c["marked_share_of_the_five"] / c["labelled_share_of_the_five"] for c in S["per_cell"].values())
z_cur = [x for n in (SM, WD) for r in ("reading_1", "reading_2") for x in R5[n][r]["curves"].values()]
z_pro = [x for n in (SM, WD) for r in ("reading_1", "reading_2") for x in R5[n][r]["project"].values()]
g_all = R1[SM]["G"]["values"] + R1[WD]["G"]["values"]
scr_all = [S["Scr"][f"{n}|fast|{d}"] for n in (SM, WD) for d in range(6)] + [sv(n, "scratch", "fastlong", d) for n in (SM, WD) for d in range(3)]
AGAIN_NAME = "larger__slow__octa500_3m__unet_w32__k5__d2__C1_s0.json"
REC_BUILD = json.loads((BUILD / "runs" / AGAIN_NAME).read_text())
REC_AGAIN = json.loads((HERE / "runs" / AGAIN_NAME).read_text())
again_diff = sorted(x.strip("/") for x in differing(REC_BUILD, REC_AGAIN))
NOT_A_NUMBER_OF_THE_RUN = {"addendum", "ended_utc", "eval_time_s", "init_weights/file", "init_weights/record", "load_average", "load_average_at_end", "load_average_at_start", "s_per_step", "started_utc",
                           "train_time_s", "wall_s", "written", "written_utc"}
assert set(again_diff) <= NOT_A_NUMBER_OF_THE_RUN, again_diff
assert REC_BUILD["losses"] == REC_AGAIN["losses"] and REC_BUILD["per_image"] == REC_AGAIN["per_image"] and REC_BUILD["counts"] == REC_AGAIN["counts"] and REC_BUILD["threshold"] == REC_AGAIN["threshold"]
assert REC_AGAIN["fine_tuned_weights_kept"] is False and REC_AGAIN["code_sha256"] == REC_BUILD["code_sha256"] and REC_AGAIN["addendum_sha256"] == REC_BUILD["addendum_sha256"]
N_AGAIN = len(leaves(REC_BUILD))
DD = R2["DD"]
loo_r2 = [NU[k]["R2"] for k in LOO]
margin = [x["E_difference"] - x["half_of_abs_m"] for x in loo_r2]
k_min = LOO[margin.index(min(margin))]
by_block: dict[str, float] = {}
for r in JOBS:
    if r.get("kind") in ("few", "pre", "zero"):
        by_block[r["block"].split(":")[0]] = by_block.get(r["block"].split(":")[0], 0.0) + r["wall_s"] / 60.0
spent = sum(by_block.values())
g2 = {n: msh3(R1[n]["G2_per_draw"]) for n in (SM, WD)}
lost = [c["loses_to_its_threshold"] for c in S["per_cell"].values()]
lost_by_group = []
for _n in (SM, WD):
    for _inits in (["scratch", "scratch_b"], PROJECT, CURVES):
        for _v in ("fast", "fastlong", "slow"):
            _x = [c["loses_to_its_threshold"] for k, c in S["per_cell"].items() if k.split("|")[0] == _n and k.split("|")[1] in _inits and k.split("|")[2] == _v]
            if _x:
                lost_by_group.append(sum(_x) / len(_x))
PRE = S["pre_trainings"]
pre_project = [v["loss_end_mean_last_50"] for v in PRE.values() if v["set"] in ("U", "N")]
pre_curves = [v["loss_end_mean_last_50"] for v in PRE.values() if v["set"] in ("C1", "C2")]
wall = {(n, v): sorted(c["wall_s"] for k, c in S["per_cell"].items() if k.split("|")[0] == n and k.split("|")[2] == v) for n in (SM, WD) for v in ("fast", "slow", "fastlong")}
med = {k: v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2 for k, v in wall.items()}


def end_loss(n: str, a: str, v: str, draws: range) -> list[float]:
    return [cell(n, a, v, d)["loss_last_of_the_record"] for d in draws]


def rng(xs: list[float], f=u) -> str:  # noqa: ANN001
    return f"{f(min(xs))} to {f(max(xs))}"


def group_end_loss(n: str, inits: list[str], v: str) -> str:
    xs = [c["loss_last_of_the_record"] for k, c in S["per_cell"].items() if k.split("|")[0] == n and k.split("|")[1] in inits and k.split("|")[2] == v]
    return f"{min(xs):.2f} to {max(xs):.2f}"


# ------------------------------------------------------------------ the tables
def grid(n: str, v: str) -> list[str]:
    draws = range(6) if v == "fast" else range(3)
    head = "| start | " + " | ".join(f"draw {d}" for d in draws) + " |"
    lines = [head, "|---|" + "---|" * len(draws)]

    def row(name: str, f, ds=draws, fmt=u) -> None:  # noqa: ANN001
        lines.append(f"| {name} | " + " | ".join((fmt(f(d)) if d in ds else "") for d in draws) + " |")

    row("`scratch`", lambda d: sv(n, "scratch", v, d))
    row("`scratch_b`", lambda d: sv(n, "scratch_b", v, d))
    row("**Scr** (their mean)", lambda d: S["Scr"][f"{n}|{v}|{d}"])
    if v == "fast":
        row("`scratch`, 1,200 steps (`fastlong`)", lambda d: sv(n, "scratch", "fastlong", d), range(3))
    for a in PROJECT:
        row(f"`{a}`", lambda d, a=a: sv(n, a, v, d))
    row("**P** (the four of this project)", lambda d: S["P"][f"{n}|{v}|{d}"])
    for a in CURVES:
        row(f"`{a}`", lambda d, a=a: sv(n, a, v, d), range(3))
    row("**C** (the four of the curves)", lambda d: S["C"][f"{n}|{v}|{d}"], range(3))
    if v == "fast":
        row("**G = P - Scr** (R1)", lambda d: S["P"][f"{n}|{v}|{d}"] - S["Scr"][f"{n}|{v}|{d}"], fmt=p)
        row("P - `scratch` with 1,200 steps (the draws of G2)", lambda d: S["P"][f"{n}|{v}|{d}"] - sv(n, "scratch", "fastlong", d), range(3), fmt=p)
        row("C - Scr (printed, no second finding)", lambda d: S["C"][f"{n}|{v}|{d}"] - S["Scr"][f"{n}|{v}|{d}"], range(3), fmt=p)
        row("`scratch`, 1,200 steps, minus `scratch`, 600 steps (the draws of E, R6)", lambda d: sv(n, "scratch", "fastlong", d) - sv(n, "scratch", "fast", d), range(3), fmt=p)
    else:
        row(f"P - Scr (no word: {SLOW})", lambda d: S["P"][f"{n}|{v}|{d}"] - S["Scr"][f"{n}|{v}|{d}"], fmt=p)
        row("C - Scr (no word: the same sentence)", lambda d: S["C"][f"{n}|{v}|{d}"] - S["Scr"][f"{n}|{v}|{d}"], fmt=p)
    row("P - C (R4)", lambda d: S["P"][f"{n}|{v}|{d}"] - S["C"][f"{n}|{v}|{d}"], range(3), fmt=p)
    return lines


def tables() -> str:
    L: list[str] = []
    L += ["### Table 1. S of every cell that a rule reads: mean Dice over the ten validation eyes at the threshold of the harness's rule", "",
          "162 cells (the 163rd, the gate's `scratch_as_file`, is the small `scratch` cell of draw 0 again and no rule reads it). Draws 0 to 2 are the labelled images of the four earlier experiments, "
          "draws 3 to 5 are new; four eyes stand in two of the six draws (26 different of 30): the draws are not quite independent.", ""]
    for n in (SM, WD):
        for v, rate in (("fast", "0.002"), ("slow", "0.0003")):
            L += [f"**{NAME[n].capitalize()} network (`{n}`), rate {rate}, 600 steps (`{v}`); validation part, five labels**", ""] + grid(n, v) + [""]
    # ---- table 2
    L += ["### Table 2. R6, R1 and R2 (Q1): the gain at 0.002 per size, and the gain of the wider network minus that of the small one", "",
          "| | small network (`unet`) | wider network (`unet_w32`) |", "|---|---|---|"]
    L.append(f"| **R6** E, mean over draws 0 to 2 (n = 3) | {p(R6[SM]['E'])} ({pl(R6[SM]['per_draw'])}) | {p(R6[WD]['E'])} ({pl(R6[WD]['per_draw'])}) |")
    L.append(f"| R6, by the rule (line: under 0.005) | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[SM]['E'])} | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[WD]['E'])} |")
    L.append(f"| E in the twelve other readings (wider grid; best thresholds; without one eye) | {p(NU[WIDE][f'R6 {SM}']['E'])}; {p(NU[BEST][f'R6 {SM}']['E'])}; {rng([NU[k][f'R6 {SM}']['E'] for k in LOO], p)} | "
             f"{p(NU[WIDE][f'R6 {WD}']['E'])}; {p(NU[BEST][f'R6 {WD}']['E'])}; {rng([NU[k][f'R6 {WD}']['E'] for k in LOO], p)} |")
    L.append(f"| end loss of `scratch`, 600 steps, draws 0 to 2 (decides nothing) | {', '.join(f'{x:.3f}' for x in end_loss(SM, 'scratch', 'fast', range(3)))} | {', '.join(f'{x:.3f}' for x in end_loss(WD, 'scratch', 'fast', range(3)))} |")
    L.append(f"| end loss of `scratch`, 1,200 steps, draws 0 to 2 | {', '.join(f'{x:.3f}' for x in end_loss(SM, 'scratch', 'fastlong', range(3)))} | {', '.join(f'{x:.3f}' for x in end_loss(WD, 'scratch', 'fastlong', range(3)))} |")
    L.append(f"| **R1** G per draw (draws 0 to 5) | {pl(R1[SM]['G']['values'])} | {pl(R1[WD]['G']['values'])} |")
    L.append(f"| G: mean m, standard deviation s, half width h (n = 6, t = 2.571) | {p(R1[SM]['G']['m'])}, {u(R1[SM]['G']['s'])}, {u(R1[SM]['G']['h'])} | {p(R1[WD]['G']['m'])}, {u(R1[WD]['G']['s'])}, {u(R1[WD]['G']['h'])} |")
    L.append(f"| m - h to m + h | {p(R1[SM]['G']['lo'])} to {p(R1[SM]['G']['hi'])} | {p(R1[WD]['G']['lo'])} to {p(R1[WD]['G']['hi'])} |")
    L.append(f"| G2, mean over draws 0 to 2 of P - S(`scratch`, 1,200 steps) (n = 3) | {p(R1[SM]['G2'])} ({pl(R1[SM]['G2_per_draw'])}) | {p(R1[WD]['G2'])} ({pl(R1[WD]['G2_per_draw'])}) |")
    L.append(f"| **word of R1** | **{R1[SM]['word']}** | **{R1[WD]['word']}** |")
    L.append(f"| it carries (R6) | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[SM]['E'])} | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[WD]['E'])} |")
    L.append(f"| marks beside the word of R1 | none | none |")
    L.append(f"| G and G2 in the twelve other readings | G {rng([NU[k][f'R1 {SM}']['m'] for k in NU if k != OWN], p)}; G2 {rng([NU[k][f'R1 {SM}']['G2'] for k in NU if k != OWN], p)} | "
             f"G {rng([NU[k][f'R1 {WD}']['m'] for k in NU if k != OWN], p)}; G2 {rng([NU[k][f'R1 {WD}']['G2'] for k in NU if k != OWN], p)} |")
    cs, cw = R1[SM]["curves_gain_draws_0_to_2"], R1[WD]["curves_gain_draws_0_to_2"]
    ps_, pw_ = R1[SM]["project_gain_draws_0_to_2"], R1[WD]["project_gain_draws_0_to_2"]
    L.append(f"| the curves' gain against the same from-scratch runs, C - Scr, draws 0 to 2 (printed; no second finding) | {p(cs['m'])} ({pl(cs['values'])}) | {p(cw['m'])} ({pl(cw['values'])}) |")
    L.append(f"| G on the same three draws, for the eye | {p(ps_['m'])} | {p(pw_['m'])} |")
    L += ["", "| R2, Q1: DD(d) = G(wider, d) - G(small, d) | |", "|---|---|"]
    L.append(f"| DD per draw (draws 0 to 5) | {pl(DD['values'])} |")
    L.append(f"| mean m, standard deviation s, half width h (n = 6, t = 2.571) | {p(DD['m'])}, {u(DD['s'])}, {u(DD['h'])} |")
    L.append(f"| m - h to m + h | {p(DD['lo'])} to {p(DD['hi'])} |")
    L.append(f"| the word before the replacement (m - h > 0 and m >= 0.010) | {R2['base_word']} |")
    L.append(f"| E(wider) - E(small) of R6; half of \\|m\\| | {p(R2['E_difference'])}; {u(R2['half_of_abs_m'])} |")
    L.append(f"| **word of R2** (\\|E(wider) - E(small)\\| is half of \\|m\\| or more) | **{R2['word']}** |")
    L.append(f"| mark | OTHER WORD AT EACH RUN'S BEST THRESHOLD ('{MARKS['R2']['at_each_runs_best_threshold']}' there: DD {p(NU[BEST]['R2']['m'])}, {p(NU[BEST]['R2']['lo'])} to {p(NU[BEST]['R2']['hi'])}; "
             f"E(wider) - E(small) {p(NU[BEST]['R2']['E_difference'])} against {u(NU[BEST]['R2']['half_of_abs_m'])}) |")
    L.append(f"| without one validation eye (ten readings) | the same word in 10 of 10: DD {rng([x['m'] for x in loo_r2], p)}, lower end {rng([x['lo'] for x in loo_r2], p)}, "
             f"E(wider) - E(small) {rng([x['E_difference'] for x in loo_r2], p)} against half of \\|m\\| {rng([x['half_of_abs_m'] for x in loo_r2])} |")
    b = R2["beside"]
    L.append(f"| printed beside it and deciding nothing: draws 0 to 2 alone (n = 3) | {p(b['draws_0_to_2']['m'])}, half width {u(b['draws_0_to_2']['h'])} ({p(b['draws_0_to_2']['lo'])} to {p(b['draws_0_to_2']['hi'])}) |")
    L.append(f"| draws 3 to 5 alone, the labelled images no experiment has used (n = 3) | {p(b['draws_3_to_5']['m'])}, half width {u(b['draws_3_to_5']['h'])} ({p(b['draws_3_to_5']['lo'])} to {p(b['draws_3_to_5']['hi'])}) |")
    L.append("| each start by itself (n = 6; agreeing counts are not confirmations) | " + ", ".join(f"`{a}` {p(b['by_start'][a]['m'])}" for a in PROJECT) + " |")
    L.append("| each initialisation by itself (n = 6; agreeing counts are not confirmations) | " + ", ".join(f"`{a}` {p(b['by_initialisation'][a]['m'])}" for a in ("scratch", "scratch_b")) + " |")
    sl = b["slow_draws_0_to_2"]
    L.append(f"| DD at 0.0003 on draws 0 to 2 (n = 3), no word | {p(sl['m'])}, half width {u(sl['h'])} ({pl(sl['values'])}); {SLOW} |")
    # ---- table 3
    L += ["", f"### Table 3. R4 (Q2): this project's pictures against random curves, draws 0 to 2 (n = 3); {KINDS}", "",
          "| | small, 0.002 | small, 0.0003 | wider, 0.002 | wider, 0.0003 |", "|---|---|---|---|---|"]
    cols = [R4[f"{n} {v}"] for n in (SM, WD) for v in ("fast", "slow")]

    def r4row(name: str, f) -> None:  # noqa: ANN001
        L.append(f"| {name} | " + " | ".join(f(c) for c in cols) + " |")

    for x in ("U", "N", "C1", "C2"):
        r4row(f"m({x}), two seeds and three draws", lambda c, x=x: u(c["m"][x]))
    r4row("inside a kind: w_P = m(N) - m(U)", lambda c: p(c["w_P"]))
    r4row("inside a kind: w_C = m(C2) - m(C1)", lambda c: p(c["w_C"]))
    for k, lab in (("U-C1", "m(U) - m(C1)"), ("U-C2", "m(U) - m(C2)"), ("N-C1", "m(N) - m(C1)"), ("N-C2", "m(N) - m(C2)")):
        r4row(f"across: {lab}", lambda c, k=k: p(c["across"][k]))
    r4row("**D**, their mean", lambda c: f"**{p(c['D'])}**")
    r4row("P - C per draw", lambda c: pl(c["P_minus_C"]["values"]))
    r4row("h_K, the half width of P - C (t = 4.303)", lambda c: u(c["h_K"]))
    r4row("D with seed 0 alone; with seed 1 alone", lambda c: f"{p(c['D_seed0'])}; {p(c['D_seed1'])}")
    r4row("conditions (1) (2) (3) (4) (5)", lambda c: " ".join("holds" if c["conditions"][k] else "FAILS" for k in "12345"))
    r4row("**word of R4 at that rate**", lambda c: f"**{c['word']}**")
    r4row("beside 'no difference shown': the largest of \\|w_P\\|, \\|w_C\\|, h_K and 0.010", lambda c: u(c["beside"]) if c["word"].startswith("no difference") else "")
    r4row("marks", lambda c: "none")
    names = [f"R4 {n} {v}" for n in (SM, WD) for v in ("fast", "slow")]
    L.append("| D in the twelve other readings | " + " | ".join(rng([NU[k][nm]["D"] for k in NU if k != OWN], p) for nm in names) + " |")
    L.append("| D at each run's best threshold (a bound, no reading) | " + " | ".join(p(NU[BEST][nm]["D"]) for nm in names) + " |")
    f5 = S["R4_after_five_labels"]
    L += ["", "| after five labels, at a size | |", "|---|---|"]
    for n in (SM, WD):
        L.append(f"| {NAME[n]} network | **{f5[n]['word']}** (D {p(f5[n]['D_fast'])} at 0.002, {p(f5[n]['D_slow'])} at 0.0003) |")
    for v, rate in (("fast", "0.002"), ("slow", "0.0003")):
        x = S["R4_size"][v]
        L.append(f"| D(wider) - D(small) at {rate} (n = 3) | {p(x['x']['m'])}, half width {u(x['x']['h'])} ({p(x['x']['lo'])} to {p(x['x']['hi'])}; per draw {pl(x['x']['values'])}); "
                 f"**{x['word']}**; beside it the largest of its half width, 0.010 and the four differences inside a kind: {u(x['beside'])}; no mark |")
    # ---- table 4
    L += ["", "### Table 4. R3: two draws of one set after labels (the second draw's two trainings minus the first draw's two, per draw of the labelled images)", "",
          "| kind | network | rate | draws | per draw | mean | half width | m - h to m + h | seed by seed (seed 0; seed 1) | word | beside it: the larger of h and 0.010 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, x in R3.items():
        kind, n, v, _, dr = key.split(" ")
        L.append(f"| {'this project (N minus U)' if kind == 'project' else 'curves (C2 minus C1)'} | {NAME[n]} | {'0.002' if v == 'fast' else '0.0003'} | {dr.replace('-', ' to ')} (n = {x['x']['n']}) | {pl(x['x']['values'])} | {p(x['x']['m'])} | "
                 f"{u(x['x']['h'])} | {p(x['x']['lo'])} to {p(x['x']['hi'])} | {p(x['by_seed'][0])}; {p(x['by_seed'][1])} | **{x['word']}** | {u(x['beside'])} |")
    L += ["", "No mark stands beside any of the ten (the same word on the wider grid, at the best thresholds and in all ten readings without one validation eye)."]
    # ---- table 5
    L += ["", f"### Table 5. R5: no label ({NOLABEL})", "",
          "| network | start | threshold of its own record | Dice there | threshold from the 140 real training eyes | Dice there |", "|---|---|---|---|---|---|"]
    for n in (SM, WD):
        for a in PROJECT + CURVES:
            grp = "project" if a in PROJECT else "curves"
            L.append(f"| {NAME[n]} | `{a}` | {R5[n]['thresholds'][a]['own']} | {u(R5[n]['reading_1'][grp][a])} | {R5[n]['thresholds'][a]['from_the_140']} | {u(R5[n]['reading_2'][grp][a])} |")
    L += ["", "| | small network | wider network |", "|---|---|---|"]
    L.append(f"| lowest of this project's four minus highest of the curves' four, own thresholds | {p(R5[SM]['reading_1']['gap'])} | {p(R5[WD]['reading_1']['gap'])} |")
    L.append(f"| the same at the thresholds from the 140 training eyes | {p(R5[SM]['reading_2']['gap'])} | {p(R5[WD]['reading_2']['gap'])} |")
    L.append(f"| **word of R5** | **{R5[SM]['word']}** | **{R5[WD]['word']}** |")
    L.append(f"| the first gap without one validation eye (printed; no mark is formed for R5) | {p(R5[SM]['gap_at_own_thresholds_without_one_eye']['lowest'])} to {p(R5[SM]['gap_at_own_thresholds_without_one_eye']['highest'])} | "
             f"{p(R5[WD]['gap_at_own_thresholds_without_one_eye']['lowest'])} to {p(R5[WD]['gap_at_own_thresholds_without_one_eye']['highest'])} |")
    z1, z2 = S["R5_size"]["reading_1"], S["R5_size"]["reading_2"]
    L += ["", f"Wider minus small, start by start for this project's four (n = 4, t = 3.182): at their own thresholds {p(z1['m'])}, half width {u(z1['h'])} ({pl(z1['values'])}); at the thresholds from the training eyes {p(z2['m'])}, "
              f"half width {u(z2['h'])} ({pl(z2['values'])}): **{S['R5_size']['word']}**."]
    # ---- table 6
    ap = S["apart"]
    L += ["", "### Table 6. What two initialisations of the from-scratch arm, and two seeds of a pre-training, lie apart after five labels", "",
          "| network | rate | draws | `scratch` minus `scratch_b`, per draw | root mean square | mean |", "|---|---|---|---|---|---|"]
    for n in (SM, WD):
        for v, dr, rate in (("fast", "0-5", "0.002"), ("slow", "0-2", "0.0003")):
            x = ap["two_initialisations"][f"{n} {v} draws {dr}"]
            L.append(f"| {NAME[n]} | {rate} | {dr.replace('-', ' to ')} (n = {len(x['values'])}) | {pl(x['values'])} | {u(x['rms'])} | {p(x['mean'])} |")
    L += ["", "| set | network | rate | draws | seed 0 minus seed 1: root mean square | mean | largest |", "|---|---|---|---|---|---|---|"]
    for n in (SM, WD):
        for v, rate in (("fast", "0.002"), ("slow", "0.0003")):
            for st in ("U", "N", "C1", "C2"):
                dr = "0-5" if (v == "fast" and st in ("U", "N")) else "0-2"
                x = ap["two_seeds_of_a_pre_training"][f"{st} {n} {v} draws {dr}"]
                L.append(f"| {st} | {NAME[n]} | {rate} | {dr.replace('-', ' to ')} (n = {len(x['values'])}) | {u(x['rms'])} | {p(x['mean'])} | {u(x['largest'])} |")
    # ---- table 7
    L += ["", "### Table 7. Thresholds, what a run loses to its threshold, the loss at the end, ceilings (printed for every cell; they decide nothing)", "",
          "| network | arm | rate, steps | cells | thresholds chosen | lost to the threshold rule: mean (largest) | loss at the end (mean of the last 50 steps) |", "|---|---|---|---|---|---|---|"]
    for n in (SM, WD):
        for grp, inits in (("from scratch (two initialisations)", ["scratch", "scratch_b"]), ("this project's four starts", PROJECT), ("the curves' four starts", CURVES)):
            for v, lab in (("fast", "0.002, 600"), ("fastlong", "0.002, 1,200"), ("slow", "0.0003, 600")):
                cs_ = [c for k, c in S["per_cell"].items() if k.split("|")[0] == n and k.split("|")[1] in inits and k.split("|")[2] == v]
                if not cs_:
                    continue
                th = sorted({c["threshold"] for c in cs_})
                lo_ = [c["loses_to_its_threshold"] for c in cs_]
                el = [c["loss_last_of_the_record"] for c in cs_]
                arm = "from scratch (`scratch` alone)" if v == "fastlong" else grp
                L.append(f"| {NAME[n]} | {arm} | {lab} | {len(cs_)} | {th[0] if th[0] == th[-1] else f'{th[0]} to {th[-1]}'} | {u(sum(lo_) / len(lo_))} ({u(max(lo_))}) | {min(el):.3f} to {max(el):.3f} |")
    L += ["", f"The wider grid (0.002 to 0.998) chooses the threshold of the harness's grid in 163 of 163 cells, so every number above is the same on both grids. 'Each run's best threshold' is the best of the 103 kept thresholds on the ten validation eyes "
              f"themselves (a bound, never a reading): a run loses {u(min(lost))} to {u(max(lost))} to its threshold, {u(sum(lost) / len(lost))} on average. One cell has a ceiling by its record's own check: the small network from scratch at 0.0003, draw 0 "
              f"(S {u(sv(SM, 'scratch', 'slow', 0))}, end loss {cell(SM, 'scratch', 'slow', 0)['loss_last_of_the_record']:.3f}); it is named and its score stands; it is E27d's cell made again. No loss is not finite. "
              "Small network, draws 0 to 2: 'made again: equal' stands beside each of the 42 cells that E27c or E27d hold. "
              f"The labelled share of the five trained images is {u(share5[0])} to {u(share5[-1])} by draw; every run marks {ratio5[0]:.2f} to {ratio5[-1]:.2f} times the labelled share on its five images. Every cell with all these columns: `table_maker_corrected/results.md`, section 'Every cell' (163 rows)."]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ the answer
def answer() -> str:
    b = R2["beside"]
    f5 = S["R4_after_five_labels"]
    z1, z2 = S["R5_size"]["reading_1"], S["R5_size"]["reading_2"]
    ap = S["apart"]["two_initialisations"]
    ini = {a: b["by_initialisation"][a] for a in ("scratch", "scratch_b")}
    sl = {n: R1[n]["slow_described_only"] for n in (SM, WD)}
    r4 = {(n, v): R4[f"{n} {v}"] for n in (SM, WD) for v in ("fast", "slow")}
    best_fast = {n: NU[BEST][f"R4 {n} fast"] for n in (SM, WD)}
    h3 = sorted(x["x"]["h"] for x in R3.values())
    m3 = sorted(x["x"]["m"] for x in R3.values())
    A: list[str] = []
    A += ["# Does a network of four times the size gain more from pre-training on simulated pictures, and does it matter which simulated pictures it saw? The few-label test with a wider network (E35)", "",
          f"Stage `octa/eval/larger/answer`, 4 December 2026, 23:56 UTC, to {END}. Rules: `larger/build/addendum.md` (fixed 19:07 UTC on 4 December, before the first training of the experiment at 19:09:51 UTC; SHA-256 "
          "`57f770944a18e30c2d8f92f94cb9c12a718804e15a4ca3db566fe05d07c2c927`, in every one of the 190 records). Records: `larger/build/runs/`. The build's tables: `larger/build/results.md` and `results.json`, written by "
          "`code/lg_tables.py` (SHA-256 `eaae0ac0f91e4a89384cb42a3b9fbbaad64830eec985e05b0a1956f0fee7d39c`) when the queue ended. Made by this stage, all in `larger/answer/`: the table maker run again (`table_maker_again/`), "
          "the second computation by separate code (`an_second.py`, `second.json`), the two held against each other (`an_compare.py`, `compare.json`), the corrected tables (`table_maker_corrected/results.md`; the second computation's own: `tables.md`), "
          "the check of the records (`an_records.py`, `records_check.json`), one cell trained again (`code_run/`, `runs/`) and the log with its clock times (`log.md`). This stage, which computed the tables twice and wrote the sentences below, is the work of an AI model; so, as far as their logs show, are the earlier stages of this experiment (the judge who wrote the design, the builder, the reader of the preflight, "
          "the stage that ran the gate and started the queue). The independent check of this stage has not been made. "
          "No test part was opened, read, listed or scored; `eval/runs` and `eval/results*` were not opened; `check_protocol.py` was not run. The scored images are the ten validation eyes of OCTA-500 3 mm (10441 to 10450); "
          "the labelled images come from its training part. OCTA-500 here is a provisional third-party copy (protocol, section 11), and about a fifth of its eyes are diseased. "
          "EVERY NUMBER BELOW IS A VALIDATION-PART NUMBER OF PROTOTYPE PICTURES, with five labels and the large-vessel label, for networks of 0.12 and 0.47 million parameters; none of them goes into a README of the package or of a data set. "
          "A point is 0.01 of Dice. This is a further experiment with rules of its own; its records are not pooled with those of E27, E27b, E27c or E27d.", ""]
    # ---------------- in short
    A += ["## In short", "",
          f"- **What was run.** All 174 trainings of the plan and the 16 readings with no label: 190 records, no block cut, no job failed, {spent:.1f} of the 360 minutes of the budget (the gate 19:09 to 19:18 UTC, the queue 19:18 to 23:46 UTC on 4 December). "
          "One network at two sizes (`unet`, 118,305 parameters; `unet_w32`, 471,617), each trained on five real labelled images of OCTA-500 for 600 steps: from scratch with two initialisations, and from eight pre-trained starts "
          "(two draws of this project's pictures, U and N; two draws of random curves, C1 and C2; two seeds of each), at the rate 0.002 and at 0.0003; training from scratch also with 1,200 steps at 0.002. Six draws of the five images for Q1, three for Q2.",
          f"- **Q1, by rule R2: {R2['word']}.** At 0.002 and 600 steps the gain of this project's four starts over training from scratch is {p(R1[SM]['G']['m'])} for the small network and {p(R1[WD]['G']['m'])} for the wider one; "
          f"the wider minus the small is {p(DD['m'])} (half width {u(DD['h'])}: {p(DD['lo'])} to {p(DD['hi'])}; six draws), which by itself would be 'worth more with the wider network'. But twice the steps move training from scratch by "
          f"{p(R6[SM]['E'])} (small) and {p(R6[WD]['E'])} (wider), and that difference, {p(R2['E_difference'])}, is more than half of {p(DD['m'])} ({u(R2['half_of_abs_m'])}): the rule replaces the word. "
          f"Mark: OTHER WORD AT EACH RUN'S BEST THRESHOLD ('worth more with the wider network' there). Neither 'worth more' nor 'no change of the gain shown' is the reading.",
          f"- **The gain at each size, by rule R1.** Small network: **{R1[SM]['word']}** ({p(R1[SM]['G']['m'])} at the same steps, {p(R1[SM]['G2'])} against training from scratch with twice the steps). "
          f"Wider network: **{R1[WD]['word']}** ({p(R1[WD]['G']['m'])}; {p(R1[WD]['G2'])} against twice the steps, which is not under the floor of 0.010). Both carry, by R6, 'AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E': "
          "training from scratch is not trained out at 0.002 at either size. Four times the steps were not run.",
          f"- **Q2, by rule R4: at both sizes 'it depends on the rate'.** At 0.002: **no difference shown between the kinds at that rate** (this project's minus the curves' {p(r4[(SM, 'fast')]['D'])} small, {p(r4[(WD, 'fast')]['D'])} wider; "
          f"the experiment would have caught 0.0100). At 0.0003: **the kinds differ at that rate (this project's above)** ({p(r4[(SM, 'slow')]['D'])} small, {p(r4[(WD, 'slow')]['D'])} wider). The size changes neither: "
          f"**no change of the difference between the kinds shown with the wider network at that rate**, at both rates (resolution 0.0100). As R4 asks, these carry: {KINDS}.",
          f"- **By-products.** R3: two draws of one set after labels, ten cases, each **no difference shown between the draws** (means {p(m3[0])} to {p(m3[-1])}; resolution 0.0100 in each). R5: at each size this project's kind "
          f"**stands apart from random curves with no label at that size** (by {p(R5[SM]['reading_2']['gap'])} to {p(R5[WD]['reading_1']['gap'])}), and **no change with size shown with no label**. R6: not trained out (above). "
          f"Two initialisations of the from-scratch arm lie {u(ap[f'{SM} fast draws 0-5']['rms'])} (small) and {u(ap[f'{WD} fast draws 0-5']['rms'])} (wider) apart at 0.002 (root mean square over six draws).",
          f"- **Two computations.** The table maker run again gives the build's tables to the last digit. A second computation by separate code agrees with it in {CMP['numbers_compared']:,} numbers (largest difference {CMP['largest_difference']['difference']:.1e}) "
          f"and {CMP['words_compared']} words; they differ in one place: the table maker prints marks beside R6 (THIN at both sizes, OTHER WORD AT EACH RUN'S BEST THRESHOLD at the small one) that do not stand by the rule, "
          "because its code compares a sentence with a number in it. A corrected table is in this folder. No word of a rule is touched by it.",
          "- **What it cannot say** (section 10): anything about networks of the size the field uses, about capillaries, about one or twenty labels, about another test; whether the wider network's larger gain at equal steps is a gain that stays or only a saving of training time; "
          "anything on a test part. It was designed after four experiments on the same ten validation eyes were seen.",
          "- **It is a 2D test** on en face pictures with labels that people drew. It says nothing about 3D tasks.", ""]
    # ---------------- 1
    A += ["## 1. The two questions", "",
          "The four earlier few-label experiments (E27, E27b, E27c, E27d) used one small network of 118,305 parameters. On OCTA-500 with one to five real labelled images they found a gain of pre-training on simulated pictures over training from scratch "
          "that by their rule is a saving of training time, and that pictures of random curves give most of. Their biggest limit is that one small network. E35 asks, with five labels, in the words of its addendum (section 1.3):", "",
          "- **Q1.** *After five real labels the gain of a network pre-trained on this project's set over the same network trained from scratch, both at 0.002, is the same for the wider network as for the small one.* Contradicted by rule R2.",
          "- **Q2.** *After five real labels a network pre-trained on this project's pictures ends where one pre-trained on random curves ends, for the small network and for the wider one.* Contradicted, per size, by rule R4, at each rate.",
          "- By-products with rules of their own and no extra training: two draws of one set after labels, per kind and size (R3); the reading with no label at both sizes (R5); whether training from scratch is trained out at 0.002 (R6); "
          "what two initialisations of the from-scratch arm lie apart.", "",
          "The small network is `unet` (`models.SmallUNet((16, 32, 64))`, 118,305 parameters), the wider one `unet_w32` (the same class with the widths 32, 64, 128; 471,617 parameters, 3.99 times). A kind is 'this project' (the sets U and N: "
          "24 simulated eyes, N the same eyes and trees with the capillary bed, added traits and noise drawn again) or 'random curves' (C1 and C2: two draws of the harness's null set). A start is a network pre-trained on one set with one seed, "
          "or training from scratch with one of two initialisations.", ""]
    # ---------------- 2
    A += ["## 2. What was known before, and when the rules were fixed", "",
          "**It was designed after numbers were seen** (addendum, section 1.1). The judge who wrote the design (4 December, 17:26 to 17:55 UTC) had seen the validation-part records of E27d and the answers of E27c and E27d; the coordinator the results "
          "of all four experiments and their checks; the builder the design with every number it quotes. In the design's words it 'was written knowing the validation numbers of E27, E27b, E27c and E27d: a further look at ten validation eyes "
          "that four experiments have looked at, not a replication'. The numbers that the questions, the arms and the rules were chosen in view of (small network, five labels, validation part): the gain of this project's four starts over training "
          "from scratch at 0.002 is +0.0140, +0.0231, +0.0261 on the three draws of the labelled images (mean 0.0211); this project's four starts minus the first curve set is +0.0015 at 0.002 and +0.0165 at 0.0003; the two draws of this project's "
          "set lie at most 0.0016 apart after labels; training from scratch ends at a loss of 0.23 to 0.27 at 0.002 and of 0.64 to 0.83 at 0.0003; with no label the four small networks of this project's kind score 0.8663 to 0.8715. "
          "The validation eyes, the draws 0 to 2 of the labelled images, the steps and the rates are the earlier experiments'. For the small network, 42 of the cells are trainings that E27c or E27d hold. "
          "What it should resolve was written down too (addendum, section 7): for Q1 a half width of 0.0066 to 0.0094 on six draws, so that 'a change of two thirds of the gain is seen, one of a third is not'; "
          "for Q2 about a point, the floor; for R6 nothing was known ('no experiment has given the from-scratch arm more steps on OCTA-500').", "",
          "**When the rules were fixed.** The design: `eval/e35_design/judge/design.md` (SHA-256 `b2ee8f9c...`). The addendum's sections 1.3, 4, 5, 7, 8 and 9 are the design's sections 4.1, 4.9, 4.10, 4.12, 4.13 and 4.14 word for word "
          "(held again here, section by section, with spaces and line ends set aside). The builder fixed the addendum at 18:40 UTC; an independent reader (18:43 to 19:03 UTC) asked for two mends of the gate's third stop rule (a file written under another name "
          "cannot have the SHA-256 of the saved file, so the gate holds the saved network entry for entry); the text was fixed again at 19:07 UTC with no training under any earlier copy, and the planted tests ran under it (328 checks, all hold). "
          "The first training on real images started at 19:09:51 UTC (the gate). The table maker `code/lg_tables.py` was last written at 18:36:53 UTC and its SHA-256 was written into the log at 19:09 UTC, before the gate; "
          "it had been tested on made-up records only.", "",
          "**What the rules are** (addendum, section 4; R1 to R6 are quoted where they are read, in section 6): S of a cell is its mean Dice over the ten validation eyes at the threshold that the harness's rule chooses from the five trained images; "
          "Scr, P and C are the means over the two from-scratch initialisations, over this project's four starts and over the curves' four; over the draws of the labelled images a mean m, a standard deviation s and a half width h = t s / root n "
          "(t = 2.571 for six draws, 4.303 for three); the floor is 0.010. Marks stand beside a word and decide nothing. No composite, and no number across rates or sizes other than those the rules name.", ""]
    # ---------------- 3
    A += ["## 3. The design as run", "",
          "| block | what | planned min (addendum) | jobs with PyTorch that ran in it | wall min |", "|---|---|---|---|---|"]
    plan_min = {"G0": 6.80, "P1": 92.00, "Z": 8.00, "A5": 77.00, "L5": 14.25, "A5b": 46.20, "S5q": 61.60, "S5s": 15.40}
    what = {"G0": "the gate: small `scratch` (fast, draw 0), the same from the untrained file of seed 100, the small network pre-trained on U again, wider `scratch` and `scratch_b` (fast, draw 0)",
            "P1": "pre-trainings: the wider network on U, N, C1, C2 with seeds 0 and 1; the small network on C2 with seeds 0 and 1", "Z": "no label: the 16 networks on the ten validation eyes, two readings each",
            "A5": "0.002, draws 0 to 2, both sizes: `scratch`, `scratch_b`, the eight starts", "L5": "0.002 with 1,200 steps, draws 0 to 2, both sizes: `scratch`",
            "A5b": "0.002, draws 3 to 5, both sizes: `scratch`, `scratch_b`, this project's four starts", "S5q": "0.0003, draws 0 to 2, both sizes: the eight starts", "S5s": "0.0003, draws 0 to 2, both sizes: `scratch`, `scratch_b`"}
    n_jobs = {}
    for r in JOBS:
        if r.get("kind") in ("few", "pre", "zero"):
            n_jobs[r["block"].split(":")[0]] = n_jobs.get(r["block"].split(":")[0], 0) + 1
    for g in plan_min:
        A.append(f"| {g} | {what[g]} | {plan_min[g]:.2f} | {n_jobs[g]} | {by_block[g]:.1f} |")
    A += [f"| all | 174 trainings (11 pre-trainings on simulated pictures alone, 163 on five real labels) and 2 jobs of readings | 321.25 | {sum(n_jobs.values())} | {spent:.1f} |", "",
          "(Three cells of A5 were trained once, in the gate, and stand there in the two right-hand columns; their planned minutes stand in A5.)", "",
          "**Nothing was cut and nothing failed.** The queue's own last line (23:46:19 UTC): 'queue ended (every job has a record): 172 jobs run in this call in 267.4 min, 0 failed, 0 jobs of the plan without a record; waited 0.1 min for the machine in all; "
          "275.3 min of jobs in all calls'. Before each block the sum of the minutes spent and of the block's planned minutes stayed under the budget of 360 (the largest, before the last block: 263.6 + 15.4). "
          "The gate held, 18 of 18 checks (19:18:03 UTC): the small `scratch` cell is E27d's record number for number, the same cell from an untrained file is that record again, the small network pre-trained on U again is the saved network "
          "bit for bit, and both wide from-scratch cells train (mean loss of the last 50 steps " + f"{cell(WD, 'scratch', 'fast', 0)['loss_last_of_the_record']:.4f} and {cell(WD, 'scratch_b', 'fast', 0)['loss_last_of_the_record']:.4f}, limit 0.45). "
          f"The first wide pre-training passed its stop rule, 3 of 3 checks (its end loss {S['pre_trainings']['larger__pre__U__octa500_3m__unet_w32__s0']['loss_end_mean_last_50']:.4f}, limit 0.31).", "",
          "**Every cell**: batch 4, windows of 64 px, AdamW, warm-up and cosine as the harness has them, seed 100 + draw (so every arm and both sizes of a draw see the same windows), a fixed number of steps, the last weights, no early stopping, "
          "no model selection; the threshold from the run's five trained images by the harness's rule. One process at a time, one thread, nice 5. A small cell took "
          f"{med[(SM, 'fast')]:.0f} s (median at 0.002), a wider one {med[(WD, 'fast')]:.0f} s; no arm is matched for time.", "",
          "**The records, checked before any score was read** (`an_records.py`, by names formed from the plan block; `log.md`): 190 records, exactly those the plan asks for (163 cells, 10 pre-trainings and the gate's one, 16 readings with no label); "
          "190 of 190 carry the addendum's SHA-256; all carry one set of fourteen code hashes (seven files of the build, seven of the harness), each the hash of the file as it lies now; the 19 files of `build/code` are those listed before the gate; "
          "`fd_guards.py` is the first test's guard (`b35c036a...`). Per record: network and parameter count, the five labelled images of its draw, the ten scored eyes in their order, steps, rate, seed, one thread, finite losses, the start file by its SHA-256 "
          "(30 files hashed again), the kept counts with their own check at 0. The 42 cells that an earlier experiment holds are equal to the earlier records, also by a comparison of my own "
          "(threshold, the Dice of each of the ten eyes on both grids, every loss). No network trained on a real image is on disk: the one call that saves a network is the pre-training on simulated pictures; "
          "`build/weights` holds the eleven networks of the pre-trainings, each with the SHA-256 of its record. By the kept counts (a check made after the tables were read) every one of the 190 records scores the same ten eyes with the same labels "
          "(one pair of pixels and labelled pixels per eye in all records), and every cell of a draw is trained on the same five images, all of the training part. "
          f"The eleven pre-trainings (2,000 steps at 0.002 on simulated pictures alone) end at a loss of {min(pre_project):.3f} to {max(pre_project):.3f} on this project's sets and of {min(pre_curves):.3f} to {max(pre_curves):.3f} on the curves.", "",
          "**Odd, and said before any score was read:** (1) one cell had company: another process with PyTorch loaded was seen beside the wider network's slow cell of draw 2 from `C1_s0` (ended 23:27:40 UTC; not a process of the queue; "
          "the queue then waited 7 s). To close this I trained that one cell again in a byte-for-byte copy of the code, alone on the machine (00:33 to 00:35 UTC on 5 December; `code_run/`, `runs/`): " +
          f"of the {N_AGAIN:,} values of its record {len(again_diff)} differ, all of them clock, seconds, load average or folder paths; the 600 losses, the Dice of each of the ten eyes, the counts at 103 thresholds and the threshold are the same. "
          "The record is taken as it is (it enters the wider network's numbers at 0.0003 of R3 and R4). The new record lies in this stage's folder and is no record of the experiment; no network was kept. (2) One record has a ceiling (Table 7). (3) `logs/tables.log` carries the table maker's one-line word for Q1 after every block; I read it "
          "while confirming that the queue had ended, before I had read the table maker. The word below is not taken from there.", ""]
    # ---------------- 4
    A += ["## 4. The two computations", "",
          "**The table maker again.** A byte-for-byte copy of `code/lg_tables.py` and of the three modules it imports, run on a byte-for-byte copy of the 190 records and of the addendum (`table_maker_again/`), under the queue's interpreter: "
          f"its `results.json` has {N_LEAVES:,} values ({N_FLOATS:,} of them decimal numbers), and 2 differ from the build's, the clock and the path of the script. The SHA-256 of the table maker in both is `eaae0ac0...`. `results.md` differs in the line with the clock. Under the package's interpreter (the same numpy) the output is the same again.", "",
          "**Read against section 4 before a word of it was trusted** (`log.md`, entry of 00:07 UTC): R1 to R6 are computed as the rules say, with the readings that section 10 declares: point 8 (each run's best threshold is the best of the 103 kept "
          "thresholds on the ten validation eyes: a bound and a mark, never a reading), point 9 (THIN and NEAR from ten computations of the rule without one validation eye, the threshold unmoved; no mark for R5 but the range of its gap; "
          "the wider grid is the same rule at the wider grid's threshold), point 10 (which draws count; G2 with P at 600 steps; 'seed by seed' in R3; 'the smallest' and 'with seed 0 alone' in R4; absolute values and the sign of 'larger / smaller' "
          "for D(wider) - D(small); R5 per size, both readings with one sign; t = 4.303 over three draws) and point 13 (the wording of the outcome that a rule does not name: 'not shown to stand apart', 'no change of the difference between the kinds shown', "
          "'not read'). Choices that section 10 does NOT declare and that I found in the code: (a) which outcomes count as 'the word' for THIN and NEAR (every word but the rule's 'otherwise'; in R2 the replaced word counts as a word); "
          "(b) in R6 the carried sentence is treated as the word and 'trained out' as no word, the other way round from the rule's grammar; (c) 'after five labels' gets no marks of its own, and two rates with two signs would print "
          "'it depends on the rate'; (d) the curves' gain of R1 and DD for each start and initialisation are printed as means without intervals. None of (a) to (d) changes a word or a mark on these records.", "",
          "**The second computation** (`an_second.py`): written from the words of sections 4 and 10 before the table maker was read and before any score was seen (its first form is kept, `an_second_as_first_written.py`); standard library only, "
          "nothing of the build or of the harness imported. It takes the Dice of each validation eye from the record itself where the table maker forms it from the kept counts, and each rule is one function that is run on the harness's grid, "
          "on the wider grid, at the best thresholds and ten times without one eye.", "",
          "| held against each other (`an_compare.py`) | compared | equal |", "|---|---|---|",
          f"| numbers (S, Scr, P, C, means, standard deviations, half widths, G, G2, DD, E, set means, w, D, h_K, gaps, spreads, thresholds, shares, end losses) | {CMP['numbers_compared']:,} | {CMP['numbers_within_1e_12']:,} within 1e-12 "
          f"({CMP['numbers_equal_to_the_last_bit']:,} to the last bit; largest difference {CMP['largest_difference']['difference']:.1e}) |",
          f"| words (of R1 to R6, of every rule on the wider grid, at the best thresholds and without each eye; 'made again' of every cell) | {CMP['words_compared']} | {CMP['words_equal']} |",
          f"| flags, lists and marks (conditions of R4, draws that count, ceilings, the marks beside each word) | {CMP['flags_compared']} | {CMP['flags_equal']} |", "",
          f"Of the {CMP['leaves_of_the_tables']:,} values of the table maker's output {CMP['leaves_held_against_the_second_computation']:,} are held against the second computation; the other {CMP['leaves_of_the_tables'] - CMP['leaves_held_against_the_second_computation']} are texts without a number, its inner flag for a word, the block name of a cell and the head (clock, paths, hashes). "
          f"One note on a number that decides nothing: the records keep each step's loss rounded to six decimals, so an end loss formed from the 50 kept losses differs from the harness's own by up to {CMP['largest_difference_of_an_end_loss_formed_from_the_50_kept_losses']:.1e}; "
          "the tables print the harness's own.", "",
          "**Where they differ: the marks beside R6. The table maker is wrong there.** It prints for the small network 'marks: OTHER WORD AT EACH RUN'S BEST THRESHOLD, THIN' and for the wider one 'marks: THIN'. Its code writes the value of E into the carried "
          "sentence ('... MOVE BY +0.0176') and compares whole sentences, so a reading in which E is +0.0175 counts as another word. By the rule the outcome is 'trained out to within half a point' or the carried sentence, and in all twelve other readings "
          f"of each size the arm is not trained out, as in the reading (Table 2: E of the small network {rng([NU[k][f'R6 {SM}']['E'] for k in NU if k != OWN], p)}, of the wider {rng([NU[k][f'R6 {WD}']['E'] for k in NU if k != OWN], p)}; the line is 0.005). "
          "A mark stands beside a word where the word is another; here it is the same: **no mark stands beside R6.** I had expected this from reading the code, before it was run. "
          "The corrected table is written here, and neither the records nor the build's code are changed: `code_corrected/lg_tables.py` (a copy with one function added and three comparisons changed; `lg_tables_correction.diff`; SHA-256 `d12c04c4f7b7...`) "
          "writes `table_maker_corrected/results.md`, in which the two lines of R6 lose their marks and nothing else differs from the build's tables; against it the second computation agrees in every number, word and mark "
          f"({CMP_C['numbers_compared']:,}, {CMP_C['words_compared']}, {CMP_C['flags_compared']}). The build's planted tests of the tables (25 checks on made-up records) hold on the corrected copy as they do on the unchanged one: none of them is a check of the marks beside R6, which is why they did not show the error. "
          "The marks of R6 decide nothing, and R1 and R2 use E as a number: no word is touched.", ""]
    # ---------------- 5
    A += ["## 5. The tables", "",
          "All from the second computation (`second.json`), which agrees with the table maker as said above; validation part of OCTA-500, five labels, large-vessel label. The same tables alone: `tables.md`.", "", tables()]
    # ---------------- 6
    A += ["## 6. The reading: what the tables say by the rules that were fixed beforehand, and nothing more", "",
          f"Every sentence of this section carries: {RIDER}. The words in bold are the words that the rules give; each was printed by both computations.", "",
          "**R6 first, because R1 and R2 use it.** Rule: 'E(n) = the mean over draws 0 to 2 of S(n, `scratch`, fastlong, d) - S(n, `scratch`, fast, d). Trained out to within half a point if |E| < 0.005; otherwise every gain at that size carries "
          "AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E.'",
          f"- Small network: E = {p(R6[SM]['E'])} (three draws: {pl(R6[SM]['per_draw'])}). Not under 0.005: every gain at that size carries **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[SM]['E'])}**.",
          f"- Wider network: E = {p(R6[WD]['E'])} (three draws: {pl(R6[WD]['per_draw'])}): every gain at that size carries **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[WD]['E'])}**.",
          f"- Four times the steps were not run. The loss at the end is printed and decides nothing (Table 2). No mark (section 4). ({RIDER}; rate 0.002.)", "",
          "**R1, the gain at one size, at 0.002.** Rule: 'G(n, d) = P(n, fast, d) - Scr(n, fast, d), six draws. gain if m - h > 0 and m >= 0.010; cost if m + h < 0 and m <= -0.010; otherwise no gain or cost shown [...]. Beside it G2(n) = the mean over draws 0 to 2 "
          "of P - S(n, `scratch`, fastlong, d): where the word is 'gain' and G2 is under 0.010 the word is a gain over training from scratch at the same steps that twice the steps close, with both numbers.' The four starts against the same from-scratch runs are ONE finding.",
          f"- Small network (0.12 million parameters): G = {p(R1[SM]['G']['m'])}, half width {u(R1[SM]['G']['h'])} ({p(R1[SM]['G']['lo'])} to {p(R1[SM]['G']['hi'])}; six draws). m - h is above zero and m is 0.010 or more, and G2 = {p(R1[SM]['G2'])} (three draws) is under 0.010: "
          f"**{R1[SM]['word']}**, with both numbers: {p(R1[SM]['G']['m'])} at the same steps, {p(R1[SM]['G2'])} against training from scratch with twice the steps. It carries AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[SM]['E'])}. No mark. "
          f"The curves' gain against the same runs is printed and is no second finding: {p(R1[SM]['curves_gain_draws_0_to_2']['m'])} (three draws). ({RIDER}; rate 0.002.)",
          f"- Wider network (0.47 million parameters): G = {p(R1[WD]['G']['m'])}, half width {u(R1[WD]['G']['h'])} ({p(R1[WD]['G']['lo'])} to {p(R1[WD]['G']['hi'])}; six draws); G2 = {p(R1[WD]['G2'])} (three draws) is not under 0.010: "
          f"**{R1[WD]['word']}**. It carries AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {p(R6[WD]['E'])}. No mark. The curves' gain against the same runs, printed and no second finding: {p(R1[WD]['curves_gain_draws_0_to_2']['m'])} (three draws). ({RIDER}; rate 0.002.)", "",
          "**R2, Q1.** Rule: 'DD(d) = G(wider, d) - G(small, d), six draws, the same labelled images and windows at both sizes. Worth more with the wider network if m - h > 0 and m >= 0.010; worth less with the wider network if m + h < 0 and m <= -0.010; "
          "otherwise no change of the gain shown [...]. Where the word is 'more' or 'less' and |E(wider) - E(small)| of R6 is half of |m| or more, the word is replaced by the gain changes with the size, and so does what twice the steps give training from scratch: not told apart.'",
          f"- DD = {p(DD['m'])}, standard deviation {u(DD['s'])}, half width {u(DD['h'])}: {p(DD['lo'])} to {p(DD['hi'])} (six draws: {pl(DD['values'])}). m - h is above zero and m is 0.010 or more: the word would be 'worth more with the wider network'. "
          f"|E(wider) - E(small)| = |{p(R6[WD]['E'])} - {p(R6[SM]['E'])}| = {u(abs(R2['E_difference']))}, and half of |m| is {u(R2['half_of_abs_m'])}: it is half of |m| or more, and the word is replaced. **Q1, by R2: {R2['word']}.** "
          f"Mark: OTHER WORD AT EACH RUN'S BEST THRESHOLD (there DD is {p(NU[BEST]['R2']['m'])} and E(wider) - E(small) {p(NU[BEST]['R2']['E_difference'])}, under half of it: 'worth more with the wider network'; a bound read on the scored eyes themselves, which decides nothing). "
          f"Not THIN: all ten readings without one validation eye give the same word. ({RIDER}; rate 0.002.)",
          "- So of the three outcomes that R2 has, the one that leaves Q1 standing ('no change of the gain shown') is not the reading, and the one that would contradict it outright ('worth more with the wider network') is not the reading either: "
          "the gain at equal steps changes with the size, and the rule does not tell that change apart from the change of what twice the steps give training from scratch. "
          "The addendum does not say which words of R2 count as 'contradicted'; I give the word and do not turn it into a yes or a no. Because the word is not 'no change of the gain shown', the rule forms no sentence "
          f"'this design could tell a change of X from none'; the half width of DD is {u(DD['h'])} (the addendum's section 7 expected 0.0066 to 0.0094).",
          f"- Printed beside it and deciding nothing: DD from draws 0 to 2 alone {p(b['draws_0_to_2']['m'])} (half width {u(b['draws_0_to_2']['h'])}); from draws 3 to 5 alone, the labelled images no experiment has used, {p(b['draws_3_to_5']['m'])} (half width {u(b['draws_3_to_5']['h'])}); "
          "for each start by itself " + ", ".join(p(b["by_start"][a]["m"]) for a in PROJECT) + " and for each initialisation by itself " + ", ".join(p(ini[a]["m"]) for a in ("scratch", "scratch_b")) + " (agreeing counts are not confirmations); "
          f"DD at 0.0003 on draws 0 to 2: {p(b['slow_draws_0_to_2']['m'])} (half width {u(b['slow_draws_0_to_2']['h'])}), {SLOW}, and no word.", "",
          "**R4, Q2.** Rule: 'per size and rate, draws 0 to 2. Each set gets ONE number: m(X) = the mean of S over its two seeds and the three draws. Inside a kind: w_P = m(N) - m(U), w_C = m(C2) - m(C1). Across: m(U) - m(C1), m(U) - m(C2), m(N) - m(C1), m(N) - m(C2); "
          "D their mean; h_K the half width of P - C over the three draws. The kinds differ at that rate (this project's above, or below) if (1) the four across have one sign, (2) the smallest of them is larger than both |w_P| and |w_C|, (3) |D| >= 0.010, (4) |D| > h_K, "
          "(5) D has that sign with seed 0 alone and with seed 1 alone. Otherwise no difference shown between the kinds at that rate, with the largest of |w_P|, |w_C|, h_K and 0.010 beside it. After five labels, at a size: 'the kinds differ' only where both rates give the word "
          "with one sign; it depends on the rate where one does, with both numbers; 'no difference shown between the kinds' where neither.'"]
    for n in (SM, WD):
        f_, s_ = r4[(n, "fast")], r4[(n, "slow")]
        A.append(f"- {NAME[n].capitalize()} network, 0.002: D = {p(f_['D'])} (across {pl(list(f_['across'].values()))}; inside w_P {p(f_['w_P'])}, w_C {p(f_['w_C'])}; h_K {u(f_['h_K'])}; seed 0 alone {p(f_['D_seed0'])}, seed 1 alone {p(f_['D_seed1'])}; three draws). "
                 f"Conditions (1), (2) and (5) hold, (3) and (4) fail: **{f_['word']}**; beside it the largest of |w_P|, |w_C|, h_K and 0.010: {u(f_['beside'])}, which is how large a difference between the kinds this experiment would have caught at that size and rate. No mark. "
                 f"At 0.0003: D = {p(s_['D'])} (across {pl(list(s_['across'].values()))}; inside w_P {p(s_['w_P'])}, w_C {p(s_['w_C'])}; h_K {u(s_['h_K'])}; seed 0 alone {p(s_['D_seed0'])}, seed 1 alone {p(s_['D_seed1'])}; three draws). All five conditions hold: "
                 f"**{s_['word']}**. No mark. **After five labels, {NAME[n]} network: {f5[n]['word']}** (D {p(f5[n]['D_fast'])} at 0.002, {p(f5[n]['D_slow'])} at 0.0003). ({RIDER}; {KINDS}.)")
    A.append(f"- The two sizes side by side, D(wider) - D(small) with its interval over the three draws: at 0.002 {p(S['R4_size']['fast']['x']['m'])} (half width {u(S['R4_size']['fast']['x']['h'])}), at 0.0003 {p(S['R4_size']['slow']['x']['m'])} (half width {u(S['R4_size']['slow']['x']['h'])}). "
             f"Neither is 0.010 or more: **{S['R4_size']['fast']['word']}**, at 0.002 and at 0.0003; beside each the largest of its half width, 0.010 and the four differences inside a kind: {u(S['R4_size']['fast']['beside'])} and {u(S['R4_size']['slow']['beside'])}. No mark. ({RIDER}; {KINDS}.)")
    A += ["- **Q2, by R4:** at 0.002 Q2 is not contradicted at either size (no difference shown; resolution 0.0100); at 0.0003 it is contradicted at both sizes (the kinds differ, this project's above); after five labels the rule's word at each size is 'it depends on the rate'.", ""]
    # ---------------- 7
    A += ["## 7. The by-products, each by its rule", "",
          "**R3, two draws of one set.** Rule: 'per kind, size and rate, draws 0 to 2 (for this project's kind at 0.002 also on six): the second draw's two trainings minus the first draw's two, per draw of the labelled images. The draws differ if the interval excludes zero, "
          "|m| >= 0.010 and the two differences seed by seed have one sign; otherwise no difference shown between the draws, with the larger of h and 0.010. Never 'washed out', never 'one draw is enough'.'",
          f"- All ten cases (Table 4): **no difference shown between the draws**. N minus U and C2 minus C1 lie between {p(m3[0])} and {p(m3[-1])}, with half widths of {u(h3[0])} to {u(h3[-1])}; no |m| reaches 0.010. Beside each word the larger of h and 0.010: 0.0100 in all ten, "
          f"which is how large a difference between two draws this experiment would have caught. (In one case, the curves with the small network at 0.0003, the interval excludes zero, {p(R3['curves unet slow draws 0-2']['x']['lo'])} to {p(R3['curves unet slow draws 0-2']['x']['hi'])}; "
          f"the mean {p(R3['curves unet slow draws 0-2']['x']['m'])} is under the floor.) No mark. ({RIDER}; one second draw of each kind.)", "",
          "**R5, no label.** Rule: 'per size: each of the eight networks at its own threshold and at the threshold from the 140 real training eyes. Stands apart from random curves with no label at that size if the lowest of this project's four lies 0.010 or more above "
          "the highest of the curves' four in both readings. The wider network minus the small one, start by start for this project's four (t = 3.182): scores higher / lower with no label if |m| >= 0.010 and the interval excludes zero in both readings; "
          "otherwise 'no change with size shown with no label'.'",
          f"- Small network: the lowest of this project's four minus the highest of the curves' four is {p(R5[SM]['reading_1']['gap'])} at their own thresholds and {p(R5[SM]['reading_2']['gap'])} at the thresholds from the training eyes: **{R5[SM]['word']}**. "
          f"Wider network: {p(R5[WD]['reading_1']['gap'])} and {p(R5[WD]['reading_2']['gap'])}: **{R5[WD]['word']}**. (This project's eight networks score {u(min(list(R5[SM]['reading_1']['project'].values()) + list(R5[WD]['reading_1']['project'].values())))} to "
          f"{u(max(list(R5[SM]['reading_2']['project'].values()) + list(R5[WD]['reading_2']['project'].values())))}, the curves' eight {u(min(list(R5[SM]['reading_1']['curves'].values()) + list(R5[WD]['reading_1']['curves'].values())))} to "
          f"{u(max(list(R5[SM]['reading_2']['curves'].values()) + list(R5[WD]['reading_2']['curves'].values())))}; Table 5.) ({RIDER}, read here with no label; {NOLABEL}.)",
          f"- Wider minus small, this project's four starts: {p(z1['m'])} (half width {u(z1['h'])}) at their own thresholds, {p(z2['m'])} (half width {u(z2['h'])}) at the thresholds from the training eyes: **{S['R5_size']['word']}**. "
          f"The rule names no number to stand beside this word; by its own conditions (0.010 or more and an interval that excludes zero, in both readings) a change of 0.010 would have been caught, the half widths being {u(z1['h'])} and {u(z2['h'])}. ({NOLABEL}.)", "",
          "**R6, is training from scratch trained out at 0.002?** Read in section 6: not at either size (E "
          f"{p(R6[SM]['E'])} and {p(R6[WD]['E'])}; the line is 0.005). At 0.0003 the rule forms no word: the arm is not trained out there (end loss {group_end_loss(SM, ['scratch', 'scratch_b'], 'slow')} for the small network, "
          f"{group_end_loss(WD, ['scratch', 'scratch_b'], 'slow')} for the wider, where the pre-trained arms end at {group_end_loss(SM, PROJECT + CURVES, 'slow')} and {group_end_loss(WD, PROJECT + CURVES, 'slow')}).", "",
          "**What two initialisations of the from-scratch arm lie apart** (printed; no rule gives it a word; Table 6). `scratch` minus `scratch_b`, root mean square over the draws: at 0.002 "
          f"{u(ap[f'{SM} fast draws 0-5']['rms'])} for the small network and {u(ap[f'{WD} fast draws 0-5']['rms'])} for the wider (six draws; single draws up to {u(max(abs(x) for x in ap[f'{SM} fast draws 0-5']['values']))} and "
          f"{u(max(abs(x) for x in ap[f'{WD} fast draws 0-5']['values']))}); at 0.0003 {u(ap[f'{SM} slow draws 0-2']['rms'])} and {u(ap[f'{WD} slow draws 0-2']['rms'])} (three draws). "
          f"Two seeds of one pre-training lie {u(min(seed_rms))} to {u(max(seed_rms))} apart after labels (root mean square, by set, size and rate; sixteen cases).", ""]
    # ---------------- 8
    A += ["## 8. A description: what I would add (not a reading)", "",
          "Everything in this section is a description. Points marked **(printed)** are numbers that the addendum said would be printed beside a word; points marked **(after the numbers)** were chosen by me after the numbers of this experiment were seen, "
          "and weigh less for that. None of them makes or unmakes a word of sections 6 and 7. No number is formed across sizes or rates other than those the rules name: where two sizes are held together, their numbers stand side by side.", "",
          f"1. **(after the numbers) How near the word of Q1 lies to its two neighbours.** Three lines decide the word of R2, and DD lies close to each. The floor: m = {p(DD['m'])} is 0.010 or more by {u(DD['m'] - 0.01)} "
          f"(without one validation eye {rng([x['m'] for x in loo_r2], p)}); under it the word would be 'no change of the gain shown'. Zero: the lower end of the interval is {p(DD['lo'])} (without one eye {rng([x['lo'] for x in loo_r2], p)}). "
          f"The replacement: E(wider) - E(small) = {p(R2['E_difference'])} against the line {u(R2['half_of_abs_m'])} (without one eye the smallest margin is {u(min(margin))}, {k_min}: {p(NU[k_min]['R2']['E_difference'])} against {u(NU[k_min]['R2']['half_of_abs_m'])}); "
          "at each run's best threshold it is under the line, and the word there is 'worth more with the wider network'. The rule's own marks say this as far as they go: not THIN, one OTHER WORD AT EACH RUN'S BEST THRESHOLD. "
          "I would not lean on the difference between this word and either neighbour: a tenth of a point of Dice separates them.",
          f"2. **(printed; the intervals of the last two are after the numbers) The three new draws, and one initialisation alone.** On draws 3 to 5, the labelled images that no experiment had used, DD is {p(b['draws_3_to_5']['m'])} with a half width of {u(b['draws_3_to_5']['h'])} "
          f"({pl(b['draws_3_to_5']['values'])}); on draws 0 to 2 it is {p(b['draws_0_to_2']['m'])} with {u(b['draws_0_to_2']['h'])}. The six-draw word rests on six draws; the three new ones alone would not have shown a change. "
          f"With one initialisation of the from-scratch arm alone, as the four earlier experiments had it, the interval of DD includes zero: `scratch` {p(ini['scratch']['m'])} ({p(ini['scratch']['lo'])} to {p(ini['scratch']['hi'])}), "
          f"`scratch_b` {p(ini['scratch_b']['m'])} ({p(ini['scratch_b']['lo'])} to {p(ini['scratch_b']['hi'])}). The second initialisation is what made the interval of DD exclude zero.",
          f"3. **(after the numbers) Where the change of the gain sits: in the from-scratch arm.** Side by side, per draw (Table 1): after 600 steps at 0.002 the four project starts end at {rng([S['P'][f'{SM}|fast|{d}'] for d in range(6)])} for the small network and at "
          f"{rng([S['P'][f'{WD}|fast|{d}'] for d in range(6)])} for the wider; training from scratch ends at {rng([S['Scr'][f'{SM}|fast|{d}'] for d in range(6)])} (small) and at {rng([S['Scr'][f'{WD}|fast|{d}'] for d in range(6)])} (wider); "
          f"with 1,200 steps it ends at {rng([sv(SM, 'scratch', 'fastlong', d) for d in range(3)])} (small) and at {rng([sv(WD, 'scratch', 'fastlong', d) for d in range(3)])} (wider; three draws). "
          "The pre-trained arms of the two sizes end in ranges that overlap, the wider a little higher; training from scratch after 600 steps ends in a lower range for the wider network (draw by draw: Table 1), and twice the steps move it more (R6). "
          "That is what the word of R2 says in the rule's terms, and it is why I would read the larger gain at the wider size as a statement about 600 steps before I read it as a statement about the size.",
          f"4. **(after the numbers) Against training from scratch with twice the steps** the lead of the four starts (which had 600 steps) is G2 = {p(R1[SM]['G2'])} for the small network ({pl(R1[SM]['G2_per_draw'])}) and {p(R1[WD]['G2'])} for the wider "
          f"({pl(R1[WD]['G2_per_draw'])}). The rule asks only whether G2 is under 0.010 and gives it no interval. Over the three draws, with t = 4.303, the intervals would be {p(g2[SM][0] - g2[SM][2])} to {p(g2[SM][0] + g2[SM][2])} (small) and "
          f"{p(g2[WD][0] - g2[WD][2])} to {p(g2[WD][0] + g2[WD][2])} (wider). So for the small network the gain closes, as the four earlier experiments read it by their rule (a saving of training time). For the wider network the word stays 'gain' because "
          f"G2 is {u(R1[WD]['G2'] - 0.01)} above the line, on three draws that spread from {p(min(R1[WD]['G2_per_draw']))} to {p(max(R1[WD]['G2_per_draw']))}: whether a gain is left for the wider network once training from scratch is trained out is NOT settled here. "
          "Four times the steps were not run, and no pre-trained arm was given twice the steps.",
          f"5. **(printed, with its sentence; item 7 of section 9 below) At 0.0003, {SLOW}.** No word is formed. The four project starts minus training from scratch: {p(sl[SM]['project']['m'])} (half width {u(sl[SM]['project']['h'])}) for the small network, "
          f"{p(sl[WD]['project']['m'])} (half width {u(sl[WD]['project']['h'])}) for the wider; the curves' four: {p(sl[SM]['curves']['m'])} (half width {u(sl[SM]['curves']['h'])}) and {p(sl[WD]['curves']['m'])} (half width {u(sl[WD]['curves']['h'])}); three draws each. "
          f"DD at 0.0003 is {p(b['slow_draws_0_to_2']['m'])} (half width {u(b['slow_draws_0_to_2']['h'])}): its interval includes zero and its sign is the other way round from 0.002. At that rate it is the wider network whose from-scratch arm has got further "
          f"(end loss {group_end_loss(WD, ['scratch', 'scratch_b'], 'slow')} against {group_end_loss(SM, ['scratch', 'scratch_b'], 'slow')} for the small). So at 0.002 the larger gain is at the size whose from-scratch arm twice the steps move more (the wider), "
          "and at 0.0003 at the size whose from-scratch arm ends at the higher loss (the small). That fits point 3; it is a description of two rates side by side, the interval at 0.0003 includes zero, and it proves nothing.",
          f"6. **(after the numbers) Q2: what five labels leave of the difference between the kinds.** With no label the networks that saw this project's pictures score {u(min(list(R5[SM]['reading_1']['project'].values()) + list(R5[WD]['reading_1']['project'].values())))} or more "
          f"and those that saw random curves {u(max(list(R5[SM]['reading_2']['curves'].values()) + list(R5[WD]['reading_2']['curves'].values())))} or less (Table 5). After five labels at 0.002 the two kinds end {p(r4[(SM, 'fast')]['D'])} (small) and {p(r4[(WD, 'fast')]['D'])} (wider) apart: "
          f"under the floor, and so not read; at each run's best threshold the same differences are {p(best_fast[SM]['D'])} and {p(best_fast[WD]['D'])}, still under it. "
          f"The curves' gain over the same from-scratch runs at 0.002 is {p(R1[SM]['curves_gain_draws_0_to_2']['m'])} beside this project's {p(R1[SM]['project_gain_draws_0_to_2']['m'])} on the same three draws (small), and "
          f"{p(R1[WD]['curves_gain_draws_0_to_2']['m'])} beside {p(R1[WD]['project_gain_draws_0_to_2']['m'])} (wider): at that rate pictures of random curves give most of what this project's pictures give, at both sizes, as the earlier experiments found for the small one. "
          f"At 0.0003 this project's pictures keep a lead of {p(r4[(SM, 'slow')]['D'])} and {p(r4[(WD, 'slow')]['D'])}, in every one of the four pairings of sets, with both seeds and on every draw of the labelled images; E27c had read +0.0136 to +0.0194 there with one draw of each set. "
          f"The second draw of the curves (all new pictures) lies within {u(w_c_max)} of the first after labels, and this project's second draw within {u(w_p_max)} of its first (Table 3, w_C and w_P). The kinds differ in more than anatomy: 87 pictures against 270, and the label rule.",
          f"7. **(after the numbers) The from-scratch arm is the noisy one.** Two initialisations of training from scratch lie about a point apart at 0.002 ({u(ap[f'{SM} fast draws 0-5']['rms'])} and {u(ap[f'{WD} fast draws 0-5']['rms'])}), as much as the floor and as DD itself; "
          f"two seeds of a pre-training lie {u(min(seed_rms))} to {u(max(seed_rms))} apart. By these numbers a comparison with training from scratch would gain more from a further initialisation of scratch per draw than from a further seed of the start; "
          "the four earlier experiments had one initialisation per draw.",
          f"8. **(printed) Thresholds.** The harness's rule (of the thresholds within 0.002 of the best on the five trained images, the one nearest 0.5) costs a run {u(min(lost))} to {u(max(lost))} of Dice against the best of the 103 kept thresholds on the validation eyes, "
          f"{u(sum(lost) / len(lost))} on average (by arm, size and rate {u(min(lost_by_group))} to {u(max(lost_by_group))} on average: Table 7). The wider grid chooses the same threshold as the harness's grid in every cell. "
          "Taking the threshold rule out (each run at its best threshold, a bound and no reading) changes one word, that of Q1, which is its mark; it changes no other word of R1 to R6.",
          "9. **(after the numbers) What I would do next, if this line of 2D tests is continued at all.** The one thing this experiment leaves open that a small run could close is point 4: a from-scratch arm and a pre-trained arm with two and four times the steps, "
          "both sizes, six draws, two initialisations, with the rule for 'trained out' fixed first. It would say whether the wider network keeps a gain or only saves steps. The addendum (decision D24, point 1) leaves what follows to a new experiment; "
          f"I would weigh it against the owner's steer towards 3D tasks before spending the machine on it: on this 2D task five labels and 1,200 steps already bring training from scratch to within {pt(R1[SM]['G2'], 2)} of a point (small) and {pt(R1[WD]['G2'])} points (wider) "
          "of this project's pre-trained arms, so little is left to be decided here.", ""]
    # ---------------- 9
    A += ["## 9. The items of `FOR_THE_FINAL_COMPARISON.md` that the addendum (section 8) says it has to meet", "",
          "- **Item 7** (the kinds at both rates, with 'it depends on the rate'; a gain gets its word at 0.002 only; at 0.0003 it is printed against an arm that is not trained out, with that sentence). MET for the kinds: R4 is read at 0.002 and at 0.0003 and gives "
          "'it depends on the rate' at both sizes, with both numbers. MET for the gain as the addendum says, as a description and not as a reading: the words of R1 and R2 are formed at 0.002 only; at 0.0003 DD and the gains are printed with the sentence "
          "(section 8, point 5). One gap in the build's tables: the table maker prints DD at 0.0003 and not the gain of each size at 0.0003; the second computation gives both (Table 1). "
          "Also of item 7: the range without one validation eye stands beside the words (Tables 2 and 3), every start has two trainings, and per-draw values and both threshold grids are given (the two grids choose the same threshold in every cell).",
          "- **Item 10** (a null set for each kind; U never alone; the floor from differences inside a kind). MET: each kind has two draws (U and N; C1 and C2), U stands nowhere alone, and condition (2) of R4 holds the differences across the kinds against those "
          "inside a kind. NOT MET, as the addendum says: 'better three' (one second draw per kind, and of two different kinds of re-draw: N keeps eyes and trees, C2 is all new pictures); the earlier set of other eyes does not stand beside U at the wider size.",
          "- **Items 12 and 13** (two initialisations of scratch on every draw, the difference read against its spread over draws; 'no difference shown'; counts at every threshold; scratch tested for being trained out at the rate at which a gain is read). "
          "MET: `scratch` and `scratch_b` on all six draws at 0.002 and on three at 0.0003, at both sizes, and every difference to scratch is read against its spread over the draws (and Table 6 gives what the two lie apart); every 'otherwise' is worded "
          "'no ... shown'; the pixels marked, labelled and both are kept at 103 thresholds for each of the ten validation eyes and the five trained images of every cell, and give the record's Dice again; R6 tests the from-scratch arm at 0.002 and finds it "
          "NOT trained out at either size, so every gain carries the sentence. Giarratano is not used, so the parts of item 13 that speak of it do not apply.",
          "- **Items 15 and 16** (the resolution beside every 'no difference shown'; two seeds for every start, the same for all sets and both sizes; a mean over draws against the standard error of that mean, one set against one set; one finding, not several; "
          "the table maker's SHA-256; scheduling weights untouched). MET: 0.0100 stands beside each 'no difference shown' of R3 and R4 and beside D(wider) - D(small); every start has the seeds 0 and 1 at both sizes; R4 gives each set one number and reads means "
          "over draws against intervals with the draw as the unit; the four starts against the same from-scratch runs are one finding and the curves' gain is printed as no second one; `results.json` and `results.md` carry the table maker's SHA-256; "
          "the queue's log says twice 'the weight of the queue's scheduling group is left as it is'. NOT MET in one place, by the rule itself: R5's 'no change with size shown with no label' has no resolution beside it in the rule or the tables "
          "(section 7 gives the half widths and what follows from the rule's conditions).",
          "- **Item 18** (added to the list for this experiment): it reads the ten validation eyes a fifth time and uses three new draws of the labelled images; its numbers are validation-part numbers of prototype pictures and are quoted in no README. "
          "Held: nothing here goes into a README, and the final comparison has to say that its network, rate and number of labels were chosen in view of this validation part.", ""]
    # ---------------- 10
    A += ["## 10. What the experiment cannot say", "",
          "From the addendum's section 9, with what this run adds:", "",
          "- **Networks of the size the field uses, depth, another architecture.** One step in width, four times the parameters, of one small U-Net. The word of Q1 is not 'no change shown', but it is not 'worth more' either: 'small networks only' still stands as a limit of the four earlier experiments.",
          "- **Capillaries.** The one clean validation part asks for large vessels.",
          "- **One label or twenty; Giarratano or ROSE-1; the earlier simulator.** One test, five labels.",
          "- **Whether the small network's pre-training recipe suits the wider one.** Nothing is tuned (2,000 steps on 87 or 270 pictures at both sizes).",
          "- **A gain at 0.0003** (described only), **or training from scratch with four times the steps.** At 0.002 the from-scratch arm is not trained out at either size, so no gain here is a gain over a finished from-scratch arm.",
          "- **The scatter between draws of a set.** One second draw per kind, of two different kinds of re-draw; and the kinds differ in the number of pictures and the label rule as well as in anatomy.",
          "- **More than ten validation eyes give**, of a provisional copy with about a fifth diseased eyes, seen four times before; draws 0 to 2 are known cells for the small network; the six draws share four eyes; five labelled images per draw.",
          "- **What the final pictures will do.** The comparison of kinds and the no-label readings are of prototype sets.",
          f"- **Anything about time.** A wider cell took {med[(WD, 'fast')] / med[(SM, 'fast')]:.1f} times as long as a small one here (the addendum planned 2.3) and no arm is matched for it.",
          "- **Anything on a test part.** Nothing was scored there. Whatever this shows is to be confirmed once, on the test parts, with rules fixed first; and it was designed after four experiments on the same ten validation eyes were seen.",
          "- **Anything about 3D tasks.** Every picture here is a 2D en face projection and every label a 2D drawing by a person.", ""]
    # ---------------- 11
    A += ["## 11. What was changed after a number of this experiment was seen", "",
          "- **The rules: nothing.** The addendum is the file that was fixed at 19:07 UTC, read-only since, before the first training (19:09:51 UTC); its SHA-256 is in every one of the 190 records. In the queue no run was repeated, no start, seed, draw, rate, rule or cell exchanged or added, "
          "no block run out of its order, and no job failed or was run again.",
          "- **The code that makes a number of a run: nothing.** All 190 records carry one set of code hashes, and they are the hashes of the files as they lie now and as they were listed before the gate.",
          "- **The table maker: nothing.** `code/lg_tables.py` is the file of 18:36:53 UTC (SHA-256 `eaae0ac0...`), written before the first training. It was called after every block, so its one-line word for Q1 stood in `logs/tables.log` from 21:56 UTC on "
          "('worth more with the wider network' after the blocks A5 and L5, on three draws; the replaced word from the block A5b on, on six). The queue ran on by itself in the order and with the cut rule of the addendum; "
          "no job, rule or file was changed between those lines (the addendum's hash and the code hashes are the same in every record).",
          "- **Written during the queue by the stage that started it:** `build/lg_progress.py` (19:11 to 19:21 UTC), which prints the state of the queue and reads no score; it lies beside `code/` and is not among the hashed files.",
          "- **By this stage, before any score was seen:** `an_records.py` and the first form of `an_second.py`. I had read the lines of `logs/tables.log` with the table maker's word for Q1 after each block (words, no number) while confirming that the queue had ended; "
          "the second computation was written from the addendum after that and before the table maker was read.",
          "- **By this stage, after the numbers were seen:** (1) `an_compare.py`, written once both outputs existed, and after its first run changed to hold the end loss against the record's own number and to cover more of the table maker's output; "
          "(2) three additions to `an_second.py` (the fields of a cell that the table maker passes through; the numbers of every rule under the twelve other readings): all 6,268 values that the first form wrote are unchanged in the output of the final form; "
          "(3) the corrected copy of the table maker (the marks of R6); (4) `an_answer.py` and every sentence of this answer; the descriptions of section 8 say which of them the addendum had named. "
          "The intervals in section 8 for G2 and for one initialisation alone are mine and after the numbers.",
          "- **Trained by this stage, after the numbers were seen:** ONE cell again, the one that had another PyTorch process beside it (section 3), in a copy of the code and into this stage's own folder; it came out as the build's record. "
          "No cell was added to the experiment, and no other cell was trained again.",
          "- **Not changed, but a reader should know:** the undeclared choices of the table maker listed in section 4.", ""]
    # ---------------- 12
    A += ["## 12. For the owner, in plain words", "",
          f"**Does a network of four times the size gain more, less or the same from pre-training on simulated pictures?** With the same amount of training on five real labelled images (600 steps), more: the wider network ended {pt(R1[WD]['G']['m'])} points of Dice above "
          f"training from scratch, the small one {pt(R1[SM]['G']['m'])} points, a difference of {pt(DD['m'])} points ({pt(DD['lo'])} to {pt(DD['hi'])} over six choices of the five images; a point is 0.01 of Dice). But the rule that was fixed beforehand does not let that be called "
          f"'worth more', and the numbers show its reason. Training from scratch was not finished after 600 steps at either size, and less so for the wider network: with twice the steps it improved by {pt(R6[WD]['E'])} points (wider) and {pt(R6[SM]['E'])} points (small). "
          f"That difference is more than half of the {pt(DD['m'])} points, so the rule's word is: the gain changes with the size, and so does what twice the steps give training from scratch, and the two are not told apart. "
          f"In other words, the experiment cannot say whether simulated pre-training is worth more to a bigger network, or whether a bigger network simply takes longer to train from scratch and the pre-training saves it more of that time. "
          f"Against training from scratch with twice the steps, the small network's lead shrinks to {pt(R1[SM]['G2'], 2)} of a point (by the rule: a gain that twice the steps close, which is what the four earlier experiments found), and the wider network keeps {pt(R1[WD]['G2'])} points, "
          "which is barely over the one-point line on three choices of images. Whether anything is left for the wider network after still longer training was not run.", "",
          f"**Does it matter whether the pictures were this project's eyes or random curves?** It depends on the learning rate, in the same way at both sizes. At the higher rate (0.002) no difference is shown: {pt(r4[(SM, 'fast')]['D'])} and {pt(r4[(WD, 'fast')]['D'])} of a point, "
          f"where the experiment would have caught one point. At the lower rate (0.0003) the networks that had seen this project's eyes end {pt(r4[(SM, 'slow')]['D'])} points (small) and {pt(r4[(WD, 'slow')]['D'])} points (wider) above those that had seen random curves, "
          f"with both training seeds and both draws of each kind of picture. Before any real label the two kinds are far apart: {min(z_pro):.2f} against {min(z_cur):.2f} to {max(z_cur):.2f}. So this project's pictures do teach a network what large vessels look like and random curves do not; "
          "five real labels at the higher rate erase nearly all of that lead, and at the lower rate under two points of it are left. Making the network four times larger changed none of this.", "",
          "**This is a 2D test, and it says nothing about 3D tasks.** Every picture is a flat en face projection of a 3 mm scan, every label a drawing of the large vessels that a person made, and the score is taken on ten validation eyes of a provisional copy of OCTA-500. "
          f"On this test real labels go a long way: five labelled images take training from scratch to a Dice of {min(scr_all):.2f} to {max(scr_all):.2f}, and the whole gain at stake is {pt(min(g_all))} to {pt(max(g_all))} points. That is why the room for a gain is small here, at either size. "
          "It is no evidence for or against the expectation that simulated data are worth most where the truth is hard for people to label, as in 3D: nothing in E35 touches a volume, a voxel label or depth, and I would not carry any of its numbers over. "
          "What I would carry over is a way of working, not a number: a comparison with training from scratch has to say how long the from-scratch arm was trained, and give it more than one initialisation, or a saving of training time is read as a gain.", "",
          "**How far to trust it.** Validation part only; ten eyes that four experiments had already looked at; five labels; two sizes of one small network; prototype pictures; rules written after the earlier numbers were known. The tables were computed twice with separate code and agree "
          "(wrong marks of the table maker beside one rule are corrected and touch no word), and the one cell that I trained again came out to the last digit. The word of Q1 lies within about a tenth of a point of both of its neighbours. This stage and, as far as their logs show, the earlier ones were done by AI models, and the independent check of this stage has not been made.", ""]
    return "\n".join(A)


def main() -> int:
    (HERE / "tables.md").write_text(
        "# E35: the tables of the second computation (`an_second.py`), the corrected tables of the answer stage\n\n"
        "Validation part of OCTA-500 (eyes 10441 to 10450), five labels, large-vessel label, networks of 0.12 and 0.47 million parameters; prototype pictures; no number here goes into a README. "
        "Written by `an_answer.py` from `second.json`. These tables agree with the build's `results.md` (table maker `eaae0ac0...`) in every number and word; they differ from it in one place: "
        "the build's tables print marks beside R6 (THIN at both sizes, OTHER WORD AT EACH RUN'S BEST THRESHOLD at the small one) that come from a number inside the compared sentence; by the rule no mark stands beside R6 "
        "(`answer.md`, section 4; the same correction in the table maker's own layout: `table_maker_corrected/results.md`).\n\n" + tables())
    text = answer()
    (HERE / "answer.md").write_text(text)
    print(f"written: answer.md ({len(text):,} characters), tables.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
