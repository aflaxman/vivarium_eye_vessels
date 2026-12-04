"""The hand-written part of the results of the stage that ran the queue: logs/run_stage/notes.json. No PyTorch.

    python -I -B make_notes.py        (after fd_reading.py has written results.json from the final records;
                                       then fd_reading.py once more, which puts these notes into results.md and results.json)

The sentences are mine; the scores, differences, ranges and counts in them are taken from results.json when this runs,
so a sentence cannot drift from the tables (typed: k, the constants of the plan and of the protocol, and the clock). What a sentence CLAIMS about a reading ("carried", "reads up") is checked
against the readings of results.json by the asserts below: if a table changed, this file fails instead of lying.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
doc = json.loads((ROOT / "results.json").read_text())
T = doc["tests"]


def S(test: str, init: str, k: int) -> dict:
    return next(r for r in T[test]["scores"] if r["init"] == init and r["k"] == k)


def D(test: str, a: str, b: str, k: int) -> dict:
    return next(r for r in T[test]["to_scratch"] + T[test]["pairs"] if r["a"] == a and r["b"] == b and r["k"] == k)


def over(test: str, a: str, b: str) -> str:
    return next(c["over_k"] for kind in ("to_scratch_carried", "pairs_carried") for c in T[test][kind] if c["a"] == a and c["b"] == b)


def Z(test: str, init: str) -> float:
    return T[test]["zero_shot"][init]["score"]


def s(test: str, init: str, k: int) -> str:
    r = S(test, init, k)
    return f"{r['mean']:.3f} ± {r['sd']:.3f}"


def d(test: str, a: str, b: str, k: int) -> str:
    r = D(test, a, b, k)
    return f"{r['mean']:+.3f} ± {r['sd']:.3f}"


def m(test: str, a: str, b: str, k: int) -> str:
    return f"{D(test, a, b, k)['mean']:+.3f}"


def per(test: str, a: str, b: str, k: int) -> str:
    return " / ".join(f"{x:+.3f}" for x in D(test, a, b, k)["per_draw"])


def reads(test: str, a: str, b: str, k: int, what: str) -> None:
    got = D(test, a, b, k)["reading"]
    assert got == what, f"{test} {a} - {b} k{k}: the notes say {what!r}, the tables say {got!r}"


def is_over(test: str, a: str, b: str, what: str) -> None:
    got = over(test, a, b)
    assert got == what, f"{test} {a} - {b}: the notes say {what!r} over k, the tables say {got!r}"


def n_negative(test: str, inits: list[str], ks: list[int]) -> tuple[int, int]:
    xs = [x for i in inits for k in ks for x in D(test, i, "scratch", k)["per_draw"]]
    return sum(x < 0 for x in xs), len(xs)


G, O, RS, RD = "giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"
SC, NU, KR = "scratch", "nullcurves", "kreitner"
assert doc["jobs_with_a_record"] == doc["jobs_planned"] == 196, "the notes are written for the complete plan"
run = doc["run"]
sc2 = doc["second_computation"]

# ---- what the sentences below claim, held against the tables -------------------------------------------------
for i in (KR, "g1_units_svc", "g1_sprouts_svc"):
    reads(G, i, SC, 1, "up")
    is_over(G, i, SC, "at one k only")
is_over(G, NU, SC, "nothing")
is_over(G, "g1_sprouts_svc", NU, "carried, up")
is_over(G, "g1_sprouts_svc", KR, "carried, up")
is_over(G, "g1_units_svc", NU, "at one k only")
is_over(G, "g1_units_svc", KR, "at one k only")
is_over(G, "g1_sprouts_svc", "g1_units_svc", "at one k only")
reads(G, "g1_sprouts_svc", "g1_units_svc", 5, "up")
is_over(O, KR, SC, "carried, up")
is_over(O, "g1lumen_units_inner", SC, "carried, up")
is_over(O, "g1_units_inner", SC, "at one k only")
is_over(O, NU, SC, "at one k only")
reads(O, NU, SC, 20, "down")
is_over(O, KR, NU, "carried, up")
is_over(O, "g1lumen_units_inner", NU, "carried, up")
is_over(O, "g1_units_inner", NU, "at one k only")
is_over(O, "g1lumen_units_inner", KR, "nothing")
is_over(O, "g1_units_inner", KR, "nothing")
is_over(O, "g1_units_inner", "g1lumen_units_inner", "at one k only")
reads(O, "g1_units_inner", "g1lumen_units_inner", 1, "down")
is_over(RS, "g1s_units_svc", SC, "carried, down")
is_over(RS, "g1s_units_svc", NU, "carried, down")
is_over(RS, "g1s_units_svc", KR, "carried, down")
is_over(RS, "r2_units_all_svc", "g1s_units_svc", "carried, up")
is_over(RS, "r2_units_all_svc", SC, "nothing")
is_over(RS, KR, SC, "nothing")
is_over(RS, NU, SC, "at one k only")
reads(RS, NU, SC, 20, "down")
for i in (NU, KR, "g1_units_dvc", "g1old_units_dvc"):
    for k in (1, 5):
        reads(RD, i, SC, k, "nothing")
reads(RD, KR, NU, 1, "up")
reads(RD, KR, NU, 5, "up")
reads(RD, "g1_units_dvc", NU, 5, "up")
reads(RD, "g1old_units_dvc", NU, 5, "up")
reads(RD, "g1_units_dvc", NU, 1, "nothing")
reads(RD, "g1old_units_dvc", NU, 1, "nothing")
for i in ("g1_units_dvc", "g1old_units_dvc"):
    for k in (1, 5, 20):
        reads(RD, i, KR, k, "nothing")
neg_rs = n_negative(RS, [NU, KR, "g1s_units_svc", "r2_units_all_svc"], [1, 5, 20])
neg_g20 = n_negative(G, [NU, KR, "g1_units_svc", "g1_sprouts_svc"], [20])
neg_pic = sum(x < 0 for k in (1, 5, 20) for x in D(O, "g1_units_inner", "g1lumen_units_inner", k)["per_draw"])
up_vs_scratch_at_20 = [(t, r["a"]) for t in T for r in T[t]["to_scratch"] if r["k"] == 20 and r["reading"] == "up"]
down_vs_scratch_at_20 = [(t, r["a"], r["mean"]) for t in T for r in T[t]["to_scratch"] if r["k"] == 20 and r["reading"] == "down"]
use = {t: {u["init"]: u["reading"] for u in T[t]["use_of_labels"]} for t in T}
better_use = sorted((t, i) for t in use for i, text in use[t].items() if text.startswith("speaks for better use"))


def pts(xs: list[float]) -> str:
    """'0.4 to 0.9' (points of a score, absolute values) for a list of differences."""
    a = sorted(abs(100 * x) for x in xs)
    return f"{a[0]:.1f} to {a[-1]:.1f}"


def thr(test: str, init: str) -> str:
    t = [x for k in (1, 5, 20) for x in S(test, init, k)["thresholds"]]
    return f"{min(t)} to {max(t)}" if min(t) != max(t) else f"{min(t)}"


g20_range = pts([D(G, i, SC, 20)["mean"] for i in (NU, KR, "g1_units_svc", "g1_sprouts_svc")])
rs_small = pts([D(RS, i, SC, k)["mean"] for i in (KR, "r2_units_all_svc") for k in (1, 5, 20)])
rs_large = pts([D(RS, i, SC, k)["mean"] for i in (NU, "g1s_units_svc") for k in (1, 5, 20)])
rs_sd = [r["sd"] for r in T[RS]["scores"]] + [r["sd"] for r in T[RS]["to_scratch"] + T[RS]["pairs"]]
rd_means = [D(RD, i, SC, k)["mean"] for i in (NU, KR, "g1_units_dvc", "g1old_units_dvc") for k in (1, 5)]
rd_sds = [D(RD, i, SC, k)["sd"] for i in (NU, KR, "g1_units_dvc", "g1old_units_dvc") for k in (1, 5)]
project_sets = [(t, i) for t in T for i in T[t]["inits"] if i not in (SC, NU, KR)]
carried_up_vs_scratch = [(t, i) for t, i in project_sets if over(t, i, SC) == "carried, up"]
g1old_moves = [abs(w - h) for k in (1, 5, 20) for h, w in zip(S(RD, "g1old_units_dvc", k)["per_draw"], S(RD, "g1old_units_dvc", k)["per_draw_wide"])]
end_of_grid_dvc = {i: sum(S(RD, i, k)["at_end_of_grid"] for k in (1, 5, 20)) for i in (NU, KR, "g1_units_dvc", "g1old_units_dvc")}
wide_thr_g1old = sorted({x for k in (1, 5, 20) for x in S(RD, "g1old_units_dvc", k)["thresholds_wide"]})
ceil_dvc_scratch = sum(S(RD, SC, k)["ceilings"] for k in (1, 5, 20))
top_dvc_scratch = [x for k in (1, 5, 20) for x in S(RD, SC, k)["highest_outputs"]]

# ROSE-1 deep at k = 20: written from the readings, whatever they are
dv20 = {i: D(RD, i, SC, 20) for i in (NU, KR, "g1_units_dvc", "g1old_units_dvc")}
dv20_text = "; ".join(f"{'the null set' if i == NU else 'the earlier simulator' if i == KR else i} {r['mean']:+.3f} ± {r['sd']:.3f} ({r['reading']})" for i, r in dv20.items())
dvc_over = {(a, b): over(RD, a, b) for a, b in [(NU, SC), (KR, SC), ("g1_units_dvc", SC), ("g1old_units_dvc", SC), (KR, NU), ("g1_units_dvc", NU), ("g1old_units_dvc", NU),
                                              ("g1_units_dvc", KR), ("g1old_units_dvc", KR)]}

own_up = {k: sorted((t, r["a"]) for t in T for r in T[t]["to_scratch"] if r["k"] == k and r["reading"] == "up" and r["a"] not in (NU, KR)) for k in (1, 5, 20)}
assert own_up[1] == sorted([(G, "g1_units_svc"), (G, "g1_sprouts_svc"), (O, "g1lumen_units_inner"), (O, "g1_units_inner")]), own_up[1]
assert own_up[5] == [(O, "g1lumen_units_inner")], own_up[5]
assert sorted(up_vs_scratch_at_20) == [(RD, "g1_units_dvc"), (RD, "g1old_units_dvc")], up_vs_scratch_at_20  # nothing on the three tests with mask labels
reads(RD, NU, SC, 20, "nothing")
reads(RD, KR, SC, 20, "nothing")
assert D(RD, NU, SC, 20)["why"] == D(RD, KR, SC, 20)["why"] == "it does not hold with the wider grid"
reads(RD, "g1_units_dvc", NU, 20, "nothing")
reads(RD, "g1old_units_dvc", NU, 20, "nothing")
assert better_use == sorted([(G, KR), (G, "g1_units_svc"), (G, "g1_sprouts_svc")]), better_use
assert carried_up_vs_scratch == [(O, "g1lumen_units_inner")] and len(project_sets) == 8, carried_up_vs_scratch

n_below = sum(D(G, i, SC, 5)["per_draw"][1] < 0 for i in (NU, KR, "g1_units_svc", "g1_sprouts_svc"))
below_d1 = "all four" if n_below == 4 else f"{n_below} of the four"

# the four cells whose numbers were known beforehand: the harness's pilot records of 2 December (validation parts; numbers only)
pilot_worst = 0.0
pilot_cells = 0
for test in (G, O):
    for k in (1, 5):
        old = json.loads((ROOT.parent / "runs" / f"pilot__ft__{test}__k{k}__lr0.0003.json").read_text())
        new = json.loads((ROOT / "runs" / f"fewdev__{test}__unet__k{k}__d0__kreitner.json").read_text())
        assert [r["sid"] for r in old["per_image"]] == [r["sid"] for r in new["per_image"]] and old["threshold"] == new["threshold"]
        pilot_worst = max([pilot_worst] + [abs(a[key] - b[key]) for a, b in zip(new["per_image"], old["per_image"]) for key in a if key != "sid"])
        pilot_cells += 1

notes: dict = {}

notes["in_short"] = [
    "IN ONE PARAGRAPH. With few real labels, a start from the project's simulated sets is worth something where labels are fewest and little or nothing after that: with ONE labelled image "
    f"it reads above scratch on Giarratano (both sets, {m(G, 'g1_units_svc', SC, 1)} and {m(G, 'g1_sprouts_svc', SC, 1)} Dice, most of it one foveal draw) and on OCTA-500 (both labels, "
    f"{m(O, 'g1lumen_units_inner', SC, 1)} and {m(O, 'g1_units_inner', SC, 1)}); with FIVE only the lumen label on OCTA-500 still does ({m(O, 'g1lumen_units_inner', SC, 5)}); with TWENTY nothing "
    "does on the three tests with mask labels (on ROSE-1 deep both deep sets read above scratch at k = 20, and so would random curves but for one draw: scratch fails to train there). "
    "On ROSE-1 superficial no start ever beats scratch and the project's stricter new label is a worse start than scratch, than random curves and than the earlier simulator. "
    "Against the earlier simulator one set is carried ahead on one test (sprouts on Giarratano, at k = 1 and 5); on OCTA-500 and ROSE-1 deep no set of the project is shown to be a better "
    "start than the earlier simulator. Only the k = 1 gains on Giarratano pass the addendum's bar for \"better use of labels\"; the other gains over scratch on the tests with mask labels are, "
    "by its rule, no more than a saving of training time. What the project's sets have that the others lack is their row BEFORE any label; on three of the four tests a lead before any "
    "label is not followed by a lead as a start (on Giarratano a part of it is: at k = 1 for both sets, at k = 5 for sprouts).",

    f"WHAT RAN. {run['jobs_ok']['trainings']} of 180 trainings and {run['jobs_ok']['zero_shot_readings']} of 16 zero-shot readings have a record; none failed and none was run twice. "
    f"The queue ran once, from {run['queue_started_utc'][0][11:]} to {run['queue_ended_utc'][-1][11:19]} UTC, and never waited: at none of its looks (before every job, and every 5 s while one ran) did another process "
    f"have PyTorch loaded ({len(run['other_pytorch_processes_seen_beside_a_job'])} seen beside a job). "
    f"Every score, paired difference and reading was computed a second time from the record files with other code ({sc2['agree']} of {sc2['cells']} cells agree, and {sc2['of_them_agree']} of {sc2['readings_over_k_and_of_use_of_labels']} readings over k and of labels or training time), and "
    f"{sc2['images_of_every_record']['ok']} of {sc2['images_of_every_record']['records']} records score exactly the validation part and train on training images only. "
    "One training at a time, one thread, at nice 5; the queue set the weight of its own scheduling group to -5, as the builder's command does (by the builder's account the two queues before it did the same; I did not check that). "
    "No weight file was written, so there was none to delete. Validation parts only: nothing here is confirmed on a test part.",

    "DOES STARTING FROM A SIMULATED SET OF THE PROJECT BEAT STARTING FROM SCRATCH BY MORE THAN THE SPREAD? Carried UP over k (up at two or more k, down at none) for "
    f"{len(carried_up_vs_scratch)} of the {len(project_sets)} starts of the project: " + ("; ".join(f"{t}, {i}" for t, i in carried_up_vs_scratch) or "none") + ". "
    f"OCTA-500, the lumen label (g1lumen_units_inner): {d(O, 'g1lumen_units_inner', SC, 1)} at k = 1 and {d(O, 'g1lumen_units_inner', SC, 5)} at k = 5, nothing at k = 20 "
    f"({d(O, 'g1lumen_units_inner', SC, 20)}). At one k only: Giarratano at k = 1, both sets ({d(G, 'g1_units_svc', SC, 1)} and {d(G, 'g1_sprouts_svc', SC, 1)}; most of it is draw 0: "
    f"region 1, by the protocol's numbering a foveal region), and OCTA-500 at k = 1 for the picture label ({d(O, 'g1_units_inner', SC, 1)}, by a hair). "
    f"On ROSE-1 superficial NO start reads up at any k and the stricter new label (g1s_units_svc) is CARRIED DOWN: {m(RS, 'g1s_units_svc', SC, 1)}, {m(RS, 'g1s_units_svc', SC, 5)} and "
    f"{m(RS, 'g1s_units_svc', SC, 20)} at k = 1, 5, 20. On ROSE-1 deep nothing reads against scratch at k = 1 or 5 (means of {min(rd_means):+.2f} to {max(rd_means):+.2f} under spreads of "
    f"{min(rd_sds):.2f} to {max(rd_sds):.2f}); at k = 20 both deep sets read up ({d(RD, 'g1_units_dvc', SC, 20)} and {d(RD, 'g1old_units_dvc', SC, 20)}), but the null set and the earlier "
    f"simulator stand as far above scratch there ({m(RD, NU, SC, 20)}, {m(RD, KR, SC, 20)}) and miss the rule only on one draw of the wider grid "
    f"({D(RD, NU, SC, 20)['per_draw_wide'][1]:+.3f}, {D(RD, KR, SC, 20)['per_draw_wide'][1]:+.4f}): two of the three from-scratch networks did not finish training, and ANY start mends that. "
    "Scratch is no sound yardstick on that test (addendum 4.8).",

    "DOES IT BEAT THE NULL SET AND THE EARLIER SIMULATOR? The null set: yes, carried, for two sets: sprouts on Giarratano "
    f"({m(G, 'g1_sprouts_svc', NU, 1)} at k = 1, {m(G, 'g1_sprouts_svc', NU, 5)} at k = 5) and the lumen label on OCTA-500 ({m(O, 'g1lumen_units_inner', NU, 1)}, "
    f"{m(O, 'g1lumen_units_inner', NU, 5)}, {m(O, 'g1lumen_units_inner', NU, 20)} at k = 1, 5, 20); at one k only for units on Giarratano (k = 1) and the picture label on OCTA-500 (k = 1); "
    f"on ROSE-1 deep g1_units_dvc: {dvc_over[('g1_units_dvc', NU)]}, g1old_units_dvc: {dvc_over[('g1old_units_dvc', NU)]} (both read up at k = 5, neither at k = 1); "
    "and on ROSE-1 superficial the null set is the BETTER start than g1s_units_svc (carried, k = 1 and 5). "
    f"The earlier simulator: yes, carried, for ONE set: sprouts on Giarratano ({d(G, 'g1_sprouts_svc', KR, 1)} at k = 1, {d(G, 'g1_sprouts_svc', KR, 5)} at k = 5); at k = 1 only for units "
    f"({d(G, 'g1_units_svc', KR, 1)}). On OCTA-500 neither label reads against the earlier simulator at any k (lumen label {m(O, 'g1lumen_units_inner', KR, 1)}, "
    f"{m(O, 'g1lumen_units_inner', KR, 5)}, {m(O, 'g1lumen_units_inner', KR, 20)}), on ROSE-1 deep neither deep set does (at k = 1 the earlier simulator is ahead in the mean: "
    f"{m(RD, 'g1_units_dvc', KR, 1)} and {m(RD, 'g1old_units_dvc', KR, 1)}; at k = 20 g1_units_dvc is ahead in every draw, {d(RD, 'g1_units_dvc', KR, 20)}, under its floor of 0.066), "
    "and on ROSE-1 superficial g1s_units_svc is carried DOWN against it.",

    "DOES ANYTHING REMAIN AT k = 20? Against scratch, on the three tests with mask labels: NO gain (no cell reads up). What reads against scratch there at k = 20 is a COST of the start: " + "; ".join(f"{t}: {'the null set' if a == NU else a} {x:+.3f}" for t, a, x in down_vs_scratch_at_20)
    + f". On Giarratano {neg_g20[0]} of the {neg_g20[1]} paired differences of the four starts to scratch are negative at k = 20, by {g20_range} points in the mean (under the floor). "
    f"Between starts at k = 20: on OCTA-500 the earlier simulator and the lumen label stay above the null set ({m(O, KR, NU, 20)}, {m(O, 'g1lumen_units_inner', NU, 20)}), which is the null set "
    f"falling under scratch; on ROSE-1 superficial the old label stays above g1s_units_svc ({m(RS, 'r2_units_all_svc', 'g1s_units_svc', 20)}) and g1s_units_svc under the earlier simulator "
    f"({m(RS, 'g1s_units_svc', KR, 20)}). ROSE-1 deep at k = 20, against scratch: {dv20_text}; no gain over scratch is read as use of labels there (addendum 4.8), and against the null set neither deep set reads at k = 20 "
    f"({d(RD, 'g1_units_dvc', NU, 20)}, under its floor of 0.066; {d(RD, 'g1old_units_dvc', NU, 20)}).",

    "LABELS OR TRAINING TIME (addendum 4.7). The rule calls a gain over scratch \"better use of labels\" only if it reads up at k = 20 or is above 0.040. That holds for: "
    + f"{len(better_use)} starts, all on Giarratano (the earlier simulator, g1_units_svc and g1_sprouts_svc)"
    + f": the k = 1 gains on Giarratano ({m(G, KR, SC, 1)}, {m(G, 'g1_units_svc', SC, 1)}, {m(G, 'g1_sprouts_svc', SC, 1)} for the earlier simulator, units and sprouts), where one region is 8,281 pixels and from scratch takes its threshold at the end of the grid on a foveal region. Everything else that reads up "
    "against scratch (OCTA-500) is, by the rule, no more than a saving of training time. ROSE-1 deep is not read this way.",

    "THE COORDINATOR'S FOUR CONTRASTS. OCTA-500, lumen label against picture label: the four points that part them before any label "
    f"({Z(O, 'g1lumen_units_inner'):.3f}, {Z(O, 'g1_units_inner'):.3f}) shrink to one with real labels and that one stays: {m(O, 'g1_units_inner', 'g1lumen_units_inner', 1)}, "
    f"{m(O, 'g1_units_inner', 'g1lumen_units_inner', 5)}, {m(O, 'g1_units_inner', 'g1lumen_units_inner', 20)} at k = 1, 5, 20, negative in {neg_pic} of 9 draws; it reads (down) at k = 1 only, "
    "because the other two are under the floor of a point, which is what two trainings of one set may differ by. Giarratano, the two patterns: no difference at k = 1 "
    f"({d(G, 'g1_sprouts_svc', 'g1_units_svc', 1)}), sprouts ahead at k = 5 ({d(G, 'g1_sprouts_svc', 'g1_units_svc', 5)}, reads up), half a point at k = 20: at one k only. "
    f"ROSE-1 superficial, stricter new label against old label: the OLD label is the better start at every k (carried: {m(RS, 'r2_units_all_svc', 'g1s_units_svc', 1)}, "
    f"{m(RS, 'r2_units_all_svc', 'g1s_units_svc', 5)}, {m(RS, 'r2_units_all_svc', 'g1s_units_svc', 20)}), although the stricter label has the higher row before any label "
    f"({Z(RS, 'g1s_units_svc'):.3f} against {Z(RS, 'r2_units_all_svc'):.3f}). ROSE-1 deep, new rule against old label: not read (addendum 4.8); the starts are seed 0 of each "
    "(for g1_units_dvc the lower of its two trainings, for g1old_units_dvc the higher).",

    "A ROW BEFORE ANY LABEL IS A POOR GUIDE TO WHAT A START IS WORTH (on three tests of four). ROSE-1 superficial: the best row before any label is the worst start. ROSE-1 deep: the project's deep sets start at "
    f"{Z(RD, 'g1_units_dvc'):.3f} and {Z(RD, 'g1old_units_dvc'):.3f}, the earlier simulator at {Z(RD, KR):.3f}; after ONE labelled image they stand at {s(RD, 'g1_units_dvc', 1)}, "
    f"{s(RD, 'g1old_units_dvc', 1)} and {s(RD, KR, 1)}. OCTA-500: the earlier simulator is {100 * (Z(O, 'g1lumen_units_inner') - Z(O, KR)):.1f} points under the lumen label before any label and "
    f"{100 * D(O, 'g1lumen_units_inner', KR, 1)['mean']:.1f} points under it after one image. Giarratano: the project's networks without any real label ({Z(G, 'g1_units_svc'):.3f}, {Z(G, 'g1_sprouts_svc'):.3f}) "
    f"are level with five labelled regions from scratch ({s(G, SC, 5)}) and above one labelled region from any start.",
]

notes["per_test"] = {
    G: [
        f"Scores (Dice): from scratch {s(G, SC, 1)} / {s(G, SC, 5)} / {s(G, SC, 20)} at k = 1 / 5 / 20; units {s(G, 'g1_units_svc', 1)} / {s(G, 'g1_units_svc', 5)} / {s(G, 'g1_units_svc', 20)}; "
        f"sprouts {s(G, 'g1_sprouts_svc', 1)} / {s(G, 'g1_sprouts_svc', 5)} / {s(G, 'g1_sprouts_svc', 20)}; before any label {Z(G, 'g1_units_svc'):.3f} and {Z(G, 'g1_sprouts_svc'):.3f} "
        f"(null set {Z(G, NU):.3f}, earlier simulator {Z(G, KR):.3f}).",
        f"The k = 1 gains over scratch are mostly ONE draw: draw 0 is region 1 (by the protocol's numbering the foveal region of its scan), where from scratch takes its threshold at the lower end of the grid (0.05) and scores "
        f"{S(G, SC, 1)['per_draw'][0]:.3f}; the per-draw differences are {per(G, 'g1_units_svc', SC, 1)} (units) and {per(G, 'g1_sprouts_svc', SC, 1)} (sprouts). At k = 5 draw 1 is the draw on which "
        f"scratch does best ({S(G, SC, 5)['per_draw'][1]:.3f}), and {below_d1} starts are below it "
        f"there (sprouts by {abs(D(G, 'g1_sprouts_svc', SC, 5)['per_draw'][1]):.3f}), which is why no cell reads against scratch at k = 5.",
        f"After one labelled region every pre-trained network is worse on the validation part than before any label (null set {S(G, NU, 1)['minus_zero_shot']:+.3f}, earlier simulator "
        f"{S(G, KR, 1)['minus_zero_shot']:+.3f}, units {S(G, 'g1_units_svc', 1)['minus_zero_shot']:+.3f}, sprouts {S(G, 'g1_sprouts_svc', 1)['minus_zero_shot']:+.3f}); a description, not read by rule "
        "(addendum 4.12). The protocol found the same for the earlier simulator.",
        "‡ The validation part is not clean for the pictures of the project's sets (the stroke of the `all` label was set on regions 1 to 30; passed on unverified).",
    ],
    O: [
        f"Scores (Dice): from scratch {s(O, SC, 1)} / {s(O, SC, 5)} / {s(O, SC, 20)}; lumen label {s(O, 'g1lumen_units_inner', 1)} / {s(O, 'g1lumen_units_inner', 5)} / {s(O, 'g1lumen_units_inner', 20)}; "
        f"picture label {s(O, 'g1_units_inner', 1)} / {s(O, 'g1_units_inner', 5)} / {s(O, 'g1_units_inner', 20)}; earlier simulator {s(O, KR, 1)} / {s(O, KR, 5)} / {s(O, KR, 20)}; "
        f"null set {s(O, NU, 1)} / {s(O, NU, 5)} / {s(O, NU, 20)}.",
        f"The earlier simulator, with its authors' labels, is carried up against scratch as the lumen label is ({m(O, KR, SC, 1)}, {m(O, KR, SC, 5)} against {m(O, 'g1lumen_units_inner', SC, 1)}, "
        f"{m(O, 'g1lumen_units_inner', SC, 5)}), and the lumen label does not read against it at any k ({m(O, 'g1lumen_units_inner', KR, 1)}, {m(O, 'g1lumen_units_inner', KR, 5)}, "
        f"{m(O, 'g1lumen_units_inner', KR, 20)}; the first two have one sign and lie under the floor). So on this test the project's best set is not shown to be a better start than another "
        "group's simulator; what it has over it is the row before any label.",
        f"Two readings are thin: 'picture label over scratch at k = 1' passes with a first draw of {D(O, 'g1_units_inner', SC, 1)['per_draw'][0]:+.5f} and a mean of "
        f"{D(O, 'g1_units_inner', SC, 1)['mean']:.4f} against a spread of {D(O, 'g1_units_inner', SC, 1)['sd']:.4f}; 'picture label under lumen label' is "
        f"{D(O, 'g1_units_inner', 'g1lumen_units_inner', 1)['mean']:+.4f} at k = 1 (reads) and {D(O, 'g1_units_inner', 'g1lumen_units_inner', 5)['mean']:+.4f} at k = 5 (does not): the same point on "
        "both sides of the floor.",
        f"The thresholds from the k images stay near each start's own (lumen label {thr(O, 'g1lumen_units_inner')}, its own {T[O]['zero_shot']['g1lumen_units_inner']['threshold']}; picture label "
        f"{thr(O, 'g1_units_inner')}, its own {T[O]['zero_shot']['g1_units_inner']['threshold']}; from scratch {thr(O, SC)}; the earlier simulator {thr(O, KR)}). My reading, not measured: training further at "
        "3e-4 moves the marks towards the graders' and leaves the outputs of a network that was taught a timid label where they were; the threshold from the k images takes that up.",
    ],
    RS: [
        f"Scores (Dice): from scratch {s(RS, SC, 1)} / {s(RS, SC, 5)} / {s(RS, SC, 20)}; g1s_units_svc {s(RS, 'g1s_units_svc', 1)} / {s(RS, 'g1s_units_svc', 5)} / {s(RS, 'g1s_units_svc', 20)}; "
        f"r2_units_all_svc {s(RS, 'r2_units_all_svc', 1)} / {s(RS, 'r2_units_all_svc', 5)} / {s(RS, 'r2_units_all_svc', 20)}; earlier simulator {s(RS, KR, 1)} / {s(RS, KR, 5)} / {s(RS, KR, 20)}; "
        f"null set {s(RS, NU, 1)} / {s(RS, NU, 5)} / {s(RS, NU, 20)}.",
        f"{neg_rs[0]} of the {neg_rs[1]} paired differences to scratch on this test are negative: with 1, 5 or 20 labelled ROSE-1 images, starting from any of the four sets is at best level with "
        f"starting from nothing. The earlier simulator and the old label are {rs_small} points under scratch (under the floor: nothing); the null set and g1s_units_svc {rs_large}.",
        f"The spreads between draws are {min(rs_sd):.3f} to {max(rs_sd):.3f} here (five validation images of one instrument; at k = 20 the draws share most of their images), so one-sign cells are easy and the floor "
        "is what keeps half-point differences from being read.",
        "g1s_units_svc is ONE training (no second exists). ‡ The validation part is not clean for the pictures of the project's sets (the renderer was fitted on all 30 scans of the ROSE-1 "
        "train folder; passed on unverified): that would favour them, and they are below scratch all the same.",
    ],
    RD: [
        f"Scores (cl-F1@3): from scratch {s(RD, SC, 1)} / {s(RD, SC, 5)} / {s(RD, SC, 20)}; g1_units_dvc {s(RD, 'g1_units_dvc', 1)} / {s(RD, 'g1_units_dvc', 5)} / {s(RD, 'g1_units_dvc', 20)}; "
        f"g1old_units_dvc {s(RD, 'g1old_units_dvc', 1)} / {s(RD, 'g1old_units_dvc', 5)} / {s(RD, 'g1old_units_dvc', 20)}; earlier simulator {s(RD, KR, 1)} / {s(RD, KR, 5)} / {s(RD, KR, 20)}; "
        f"null set {s(RD, NU, 1)} / {s(RD, NU, 5)} / {s(RD, NU, 20)}.",
        f"From scratch is not a sound yardstick on this test (addendum 4.8): {ceil_dvc_scratch} of its 9 networks have a ceiling by the rule, and {len([x for x in top_dvc_scratch if x < 0.9])} "
        f"of the nine have a highest output of only {min(top_dvc_scratch):.2f} to {max(x for x in top_dvc_scratch if x < 0.9):.2f}: not finished networks after 500 to 1,000 steps on sparse centre "
        f"lines ({len([x for x in top_dvc_scratch if x >= 0.9])} of the nine, k = 20 draw 1, reaches {max(top_dvc_scratch):.3f}). Their scores stand as measured (rule 5).",
        "Over k: " + "; ".join(f"{'the null set' if a == NU else 'the earlier simulator' if a == KR else a} minus {'scratch' if b == SC else 'the null set' if b == NU else 'the earlier simulator'}: {v}"
                               for (a, b), v in dvc_over.items()) + ". The pair of the two project sets is not read.",
        "The thresholds of the pre-trained starts sit at an end of the harness's grid in " + ", ".join(f"{v} of 9 runs ({'the null set' if i == NU else 'the earlier simulator' if i == KR else i})" for i, v in end_of_grid_dvc.items())
        + f"; with the wider grid g1old_units_dvc takes {wide_thr_g1old[0]} to {wide_thr_g1old[-1]} and its nine scores move by up to {max(g1old_moves):.3f} (mean {sum(g1old_moves) / len(g1old_moves):.3f}), in "
        "either direction: a threshold taken from a few sparse labels is not stable up there, and rule 4 reads a cell only when both grids agree.",
        f"k = 20: both deep sets read up against scratch on both grids; the null set and the earlier simulator have the same difference on the harness's grid ({d(RD, NU, SC, 20)}, "
        f"{d(RD, KR, SC, 20)}) and lose the reading on the wider grid, where the one from-scratch network that finished training (draw 1, highest output {S(RD, SC, 20)['highest_outputs'][1]:.3f}) "
        f"takes a threshold of {S(RD, SC, 20)['thresholds_wide'][1]} and scores {S(RD, SC, 20)['per_draw_wide'][1]:.3f} where the harness's grid gives it {S(RD, SC, 20)['per_draw'][1]:.3f}. "
        "So these two cells say that from scratch fails in two draws of three and that any start mends it; they do not part the project's sets from random curves. And the pair that is not "
        f"read shows why it is not: g1old_units_dvc minus g1_units_dvc is {D(RD, 'g1old_units_dvc', 'g1_units_dvc', 20)['mean']:+.3f} on the harness's grid and "
        f"{D(RD, 'g1old_units_dvc', 'g1_units_dvc', 20)['wide_mean']:+.3f} on the wider one.",
        "Which saved network each deep start is: seed 0 of each; for g1_units_dvc the LOWER of its two trainings before any label, for g1old_units_dvc the higher. "
        "‡ The validation part is not clean for the pictures of the project's sets (passed on unverified).",
    ],
}

notes["surprises"] = [
    "S1 (Giarratano; against my expectation that the two patterns would not differ): sprouts reads above units at k = 5 "
    f"({d(G, 'g1_sprouts_svc', 'g1_units_svc', 5)}; {per(G, 'g1_sprouts_svc', 'g1_units_svc', 5)}), not at k = 1 ({d(G, 'g1_sprouts_svc', 'g1_units_svc', 1)}), and by half a point in every draw at "
    f"k = 20 ({d(G, 'g1_sprouts_svc', 'g1_units_svc', 20)}, under the floor). Hypotheses: chance (a fifth of cells pass 'one sign, mean above spread' with no difference); the two saved networks "
    "differ as two trainings of one set do; the pattern. Check: the second saved training of each set (seed 1 exists for both) as a start on the same draws, and ten draws at k = 5.",
    f"S2 (Giarratano, k = 20): all four pre-trained starts end below scratch, {neg_g20[0]} of {neg_g20[1]} paired differences negative ({m(G, NU, SC, 20)}, {m(G, KR, SC, 20)}, "
    f"{m(G, 'g1_units_svc', SC, 20)}, {m(G, 'g1_sprouts_svc', SC, 20)}), each under the floor. Hypothesis: the rate for training further (3e-4 against 2e-3 from scratch, both 1,000 steps) does not "
    "carry a pre-trained network all the way to the graders' policy; the protocol's caution about a saving of training time, turned round. Check: the k = 20 cells with a longer schedule or a "
    "higher rate for training further (the harness's pilot tried other rates at k = 1 and 5 only).",
    f"S3 (OCTA-500 and ROSE-1 superficial, k = 20): the NULL SET reads DOWN against scratch ({d(O, NU, SC, 20)} and {d(RS, NU, SC, 20)}). I had expected a null start to be harmless once 20 "
    "images are there. Hypothesis and check as S2. It matters for reading 'beats the null set' at k = 20: that distance is partly the null set's cost.",
    f"S4 (ROSE-1 superficial): the start with the best row before any label (g1s_units_svc, {Z(RS, 'g1s_units_svc'):.3f}) is the worst start at every k: {m(RS, 'g1s_units_svc', SC, 1)}, "
    f"{m(RS, 'g1s_units_svc', SC, 5)}, {m(RS, 'g1s_units_svc', SC, 20)} against scratch, and a point under random curves at k = 1 and 5. Hypotheses: the stricter label taught a rule of the "
    "picture that the graders do not follow and that 500 to 1,000 steps at 3e-4 do not unlearn (its centre-line scores after real labels are lower too: clDice "
    f"{S(RS, 'g1s_units_svc', 5)['beside']['cldice']:.3f} against {S(RS, SC, 5)['beside']['cldice']:.3f} from scratch at k = 5); or it is this ONE training (g1s_units_svc has no second). "
    "Check: a second training of g1s_units_svc as a start; the same cells with a longer schedule; the thick and the thin part of the label scored apart.",
    f"S5 (ROSE-1 deep; against my expectation that the project's deep sets would beat the earlier simulator clearly at k = 1 and 5): after ONE labelled image the earlier simulator's network "
    f"goes from {Z(RD, KR):.3f} to {s(RD, KR, 1)}, the project's from {Z(RD, 'g1_units_dvc'):.3f} and {Z(RD, 'g1old_units_dvc'):.3f} to {s(RD, 'g1_units_dvc', 1)} and {s(RD, 'g1old_units_dvc', 1)}; "
    f"at k = 5 the three are level ({s(RD, KR, 5)}, {s(RD, 'g1_units_dvc', 5)}, {s(RD, 'g1old_units_dvc', 5)}); at k = 20 g1_units_dvc is ahead of the earlier simulator in every draw "
    f"({d(RD, 'g1_units_dvc', KR, 20)}, under its floor) and g1old_units_dvc is not ({d(RD, 'g1old_units_dvc', KR, 20)}). Hypothesis: the 40 points before any label are 'where the graders' ring is', and one "
    "labelled image teaches that to any network that knows bright curves. What it would mean: this test does not show a deep-slab simulator to be a better start than a superficial one. "
    "Check: cl-rec@1 and the marks inside the labelled zone of the same records (protocol 11, point 3b); more draws; a deep test with labels of the whole image.",
    "S6 (how thin a reading can be): OCTA-500, picture label minus lumen label, is one point of Dice at every k and reads at k = 1 only "
    f"({D(O, 'g1_units_inner', 'g1lumen_units_inner', 1)['mean']:+.4f}; {D(O, 'g1_units_inner', 'g1lumen_units_inner', 5)['mean']:+.4f} at k = 5 is two ten-thousandths under the floor). "
    "The floor is doing its work (one training per start), and the answer to 'does the label rule of the start still matter' hangs on it. Check: the second saved training of each label as a start.",
    f"S7 (not a surprise: a check that came out as it should): the {pilot_cells} cells of the plan whose numbers were known beforehand came out to the last digit: the earlier simulator, draw 0, "
    f"Giarratano k = 1 and 5 ({S(G, KR, 1)['per_draw'][0]:.6f}, {S(G, KR, 5)['per_draw'][0]:.6f}) and OCTA-500 k = 1 and 5 ({S(O, KR, 1)['per_draw'][0]:.6f}, {S(O, KR, 5)['per_draw'][0]:.6f}) "
    f"are the harness's pilot records of 2 December, per image (largest difference of any score of any image: {pilot_worst}).",
]

notes["proposals"] = [
    "P1. Tell a SET from a TRAINING: run the same cells from the second saved training (seed 1) of each start that has one, and train a second g1s_units_svc. It decides S1, S4 and S6, costs "
    "about 45 trainings of half a minute per test, and needs a new addendum (rule 10: no start is exchanged under this one).",
    "P2. Ten draws on Giarratano at k = 1 and 5, as the protocol asks for a final comparison (end of 9.3): the gains over scratch there are as large as their spread, and one foveal draw carries them.",
    "P3. A longer schedule (or a higher rate) for training further at k = 20, and for g1s_units_svc at every k: is a start that ends below scratch slow, or wrong? (S2, S3, S4.)",
    "P4. The earlier simulator's pictures with stroke labels (the saved network `kreitnerstroke`) as a start on OCTA-500: it takes the label rule out of the comparison with the earlier "
    "simulator, which the lumen label does not beat here (the builder's proposal; I second it).",
    "P5. Before a deep-slab set is credited with anything on ROSE-1 deep: read cl-rec@1 and the marks in the zone of these records, and look for a deep test with whole-image labels (S5).",
    "P6. Confirm once on the test parts, with section 7 as it stands, the few things this form carries: the lumen label on OCTA-500 (over scratch at k = 1 and 5, over the null set at every k), "
    "sprouts on Giarratano (over the null set and the earlier simulator at k = 1 and 5), and g1s_units_svc under scratch on ROSE-1 superficial.",
]

notes["not_done"] = [
    "Nothing of the plan is missing: 180 of 180 trainings, 16 of 16 zero-shot readings.",
    "Not confirmed on any test part: this is the development form. No test part was opened, read, listed or scored; the folder restricted/_sheets/_test_part_do_not_open was not opened or listed.",
    "Not in the plan, and not run: k = 2 and 10; more than three draws; a second training of any start; another rate or schedule for training further; the full-resolution network; "
    "`kreitnerstroke` as a start. Each is a proposal above where a number invites it.",
    "No weight was deleted, because none was written: a network trained further on real images lives in the memory of its process (`fine_tuned_weights_kept: false` in every record; the "
    "harness writes a weight file only when asked, train.py line 290, and the development form does not ask).",
    "No significance test: the readings are the addendum's fixed rule on three per-draw differences (a cell without any difference passes 'one sign, mean above spread' in 21 of 100 cases; "
    "a pair is carried by chance in about 6 of 100).",
    "I did not check the grader stage's tables, the note that the renderer was fitted on the ROSE-1 train folder and Giarratano regions 1 to 30, or the coordinator's numbers for the deep starts: "
    "passed on as I got them, unverified.",
    "Per-image counts (on how many validation images one start is ahead of another) are in the records and were not tabled: the addendum reads paired differences of means and nothing else.",
    "I did not run the builder's planted tests again: the queue checks by SHA-256 that every section of them ran on the code as it is, and it started on that. What I added to the "
    "builder's evidence is the second computation of the tables, the check of every record's images, and the comparison of the four known cells with the harness's pilot records.",
]

notes["caveats"] = [
    "Small validation parts: 9 regions (of 4 scans), 10 eyes, 5 images, 5 images. A score is a mean over that few pictures.",
    "Three draws show a direction, not a size; at k = 20 the draws share most of their images, so their spread is mostly the seed's.",
    "One training per start (seed 0 of each set). The floors (0.010 Dice, 0.030 cl-F1@3, 0.066 for g1_units_dvc) stand in for what a second training would change; they decide several cells here.",
    "‡ ROSE-1 and Giarratano validation parts are not clean for the pictures of the project's sets (transfer/verify.md, section 6, point 4; passed on unverified).",
    "The starts were chosen from zero-shot tables of development parts that contain these validation parts; the learning rate for training further was chosen on the Giarratano and OCTA-500 "
    "validation parts with the earlier simulator's network (draw 0, k = 1 and 5): on those cells the earlier simulator has the rate that suited it.",
    "One small U-Net, 500 to 1,000 steps, one rate for training further: the size of a gain, and perhaps the sign of a small one at k = 20, is tied to these.",
    "A label is its graders' policy; a start whose label follows another policy has to unlearn it, and this test counts that against it.",
]

import re  # noqa: E402

ended = run["queue_ended_utc"][-1]
minutes = re.search(r"in ([0-9.]+) min", ended).group(1)
waited = re.search(r"waited ([0-9.]+) min", ended).group(1)
left = re.search(r"([0-9]+) jobs of the plan without a record", ended).group(1)
io = sc2["images_of_every_record"]
harness = run["harness_folders_against_the_snapshot_before_the_queue"]
assert all(not v["new"] and not v["gone"] and not v["changed_in_size_or_time"] for v in harness.values()), harness
assert not run["weight_files_of_this_experiment"] and not run["weights_arrays_or_pictures_written_since_the_queue_started"] and not run["restricted_few_dev_exists"]
assert io["records_that_say_their_fine_tuned_weights_were_kept"] == 0 and io["ok"] == io["records"] == 196 and not sc2["disagree"]
assert doc["versions_of_the_code_among_the_records"] == 1 and not doc["records_not_used"] and not run["jobs_failed"]
notes["answer"] = {
    "done": f"{run['jobs_ok']['trainings']} of 180 trainings and {run['jobs_ok']['zero_shot_readings']} of 16 zero-shot readings of the saved starts have a record: "
            f"{doc['jobs_with_a_record']} of {doc['jobs_planned']} jobs of the addendum's plan. None is missing ({left} jobs of the plan without a record), none failed, none was cut or run twice. "
            f"The queue was started once, with the builder's command, at {run['queue_started_utc'][0][11:]} UTC and ended at {ended[11:19]} UTC: {minutes} minutes for the 196 jobs "
            f"({run['wall_minutes_of_trainings']} minutes of trainings, {run['cpu_minutes_of_trainings']} of CPU; load average {run['load_at_start_of_a_training']['min']:.2f} to "
            f"{run['load_at_start_of_a_training']['max']:.2f}; one training at a time, one thread, nice 5, the queue's own scheduling group at -5 as the builder's command sets it). It waited {waited} minutes for other queues: no other process had PyTorch loaded at any of its looks, and the machine did not restart. "
            f"The addendum was not changed (SHA-256 {doc['addendum_sha256']}, the builder's, in every record); {doc['versions_of_the_code_among_the_records']} version of the code among the records; "
            f"{len(doc['records_not_used'])} records left out by the table maker. Every score, paired difference and reading was computed a second time from the record files with code of mine "
            f"that shares nothing with the table maker: {sc2['agree']} of {sc2['cells']} cells and {sc2['of_them_agree']} of {sc2['readings_over_k_and_of_use_of_labels']} readings over k agree; "
            f"{io['ok']} of {io['records']} records score exactly the validation part and train on training images only; the {pilot_cells} cells whose numbers were known beforehand are the "
            f"harness's pilot records per image (largest difference {pilot_worst}). Development form: no test part was opened, read, listed or scored, and nothing here is confirmed on one.",
    "weights_deleted": "None deleted, because none was ever written. A network that is trained further on real images lives in the memory of its process and ends with it: the harness writes a "
                       "weight file only when asked (train.py, line 290) and the development form does not ask. Checked at the end: "
                       f"{len(run['weights_arrays_or_pictures_written_since_the_queue_started'])} weight files, arrays or pictures among the files written under few_dev/ since the queue started "
                       f"(other than the {len(doc['charts'])} charts of numbers); {io['records_that_say_their_fine_tuned_weights_were_kept']} of {io['records']} records say their fine-tuned "
                       f"weights were kept; eval/weights holds the same {harness['weights']['entries_now']} entries as before the queue (none new, gone or changed), as do eval/runs "
                       f"({harness['runs']['entries_now']}), eval/runs_dev ({harness['runs_dev']['entries_now']}) and eval/code ({harness['code']['entries_now']}). That holds for ROSE-1 "
                       "(a term of its use) and for the other tests alike. restricted/few_dev/ does not exist: no ROSE image, label or per-pixel array was written anywhere; the charts hold numbers only.",
}

out = Path(__file__).resolve().parent / "notes.json"
out.write_text(json.dumps(notes, indent=1, ensure_ascii=False))
print(f"wrote {out}: {sum(len(v) if isinstance(v, list) else sum(len(x) for x in v.values()) for v in notes.values())} notes")
