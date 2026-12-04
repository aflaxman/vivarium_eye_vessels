"""Attempts to break the reading of the second few-label experiment, from the records alone (no PyTorch, no picture).

  A  thresholds and the marked share of every arm: can a difference be one of the threshold?
  B  per validation image and per draw: is a difference carried by one image or one draw?
  C  the 2 x 2 of start (scratch / saved network) and rate (0.0003 / 0.002) at k = 20: does training from scratch gain
     as much from the higher rate as the saved networks do? (then RATE says nothing that is special to a start)
  D  LONG: does training from scratch gain as much from four times the steps as the saved networks do?
  E  the control: is SLOW what the suspicion predicts, per draw and per image?
  F  the loss over the run, paired step by step (the runs of a draw see the same windows)
  G  the sign counts of the builder's summary
  H  the 23 rows of the builder's summary against my numbers
Writes out/break.json; prints.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as vc  # noqa: E402
import v_records as vr  # noqa: E402

OUT = vc.VERIFY / "out"
DRAWS = (0, 1, 2)
mean = vr.mean
sd = vr.sd


def rows_of(r: dict, wide: bool = False) -> list[float]:
    return [row["dice"] for row in (r["wider_grid"]["per_image"] if wide else r["per_image"])]


def per_image(a: list[dict], b: list[dict]) -> dict:
    """a minus b, image by image and draw by draw (3 draws x n images)."""
    d = [[x - y for x, y in zip(rows_of(ra), rows_of(rb))] for ra, rb in zip(a, b)]  # [draw][image]
    n = len(d[0])
    flat = [x for row in d for x in row]
    by_image = [mean([d[i][j] for i in range(3)]) for j in range(n)]
    by_draw = [mean(row) for row in d]
    loo_image = [mean([by_image[j] for j in range(n) if j != out]) for out in range(n)]
    loo_draw = [mean([by_draw[i] for i in range(3) if i != out]) for out in range(3)]
    return {"mean": mean(by_draw), "per_draw": by_draw, "per_image_mean_over_draws": by_image, "positive_of_all": [sum(x > 0 for x in flat), len(flat)],
            "images_with_one_sign_in_every_draw": sum(all(d[i][j] > 0 for i in range(3)) or all(d[i][j] < 0 for i in range(3)) for j in range(n)),
            "without_one_image": [min(loo_image), max(loo_image)], "without_one_draw": [min(loo_draw), max(loo_draw)]}


def main() -> int:
    second, first, _ = vr.load_all()
    out: dict = {}

    def recs(who: str, test: str, k: int, init: str):  # noqa: ANN202
        if who == "first":
            return [first[(test, k, d, init)] for d in DRAWS]
        return [second[(who, test, k, d, init)] for d in DRAWS]

    f4 = lambda v: " / ".join(f"{x:+.4f}" for x in v)  # noqa: E731
    u3 = lambda v: " / ".join(f"{x:.3f}" for x in v)  # noqa: E731

    # ---------------- A ----------------
    print("A. THRESHOLDS AND MARKED SHARE (validation part; draw 0 / 1 / 2)")
    a_rows = {}
    for test in vr.TESTS:
        for k in (20, 1):
            arms = [("first", "scratch"), ("slow", "scratch"), ("long", "scratch")] + [(w, s) for s in vr.STARTS[test] for w in ("first", "rate", "long")]
            for who, init in arms:
                try:
                    rr = recs(who, test, k, init)
                except KeyError:
                    continue
                thr = [r["threshold"] for r in rr]
                thw = [r["wider_grid"]["threshold"] for r in rr]
                marked = [mean([row["pred_fraction"] for row in r["per_image"]]) for r in rr]
                labelled = mean([row["label_fraction"] for row in rr[0]["per_image"]])
                wide_delta = [vr.val(r, True) - vr.val(r) for r in rr]
                a_rows[f"{test}|{k}|{who}|{init}"] = {"thresholds": thr, "thresholds_wide": thw, "marked": marked, "labelled": labelled, "validation_change_with_the_wider_grid": wide_delta}
                if k == 1 or any(t != 0.5 for t in thr):
                    print(f"  {test:10s} k={k:2d} {who:5s} {init:17s} thr {thr} wide {thw} marked {u3(marked)} (labelled {labelled:.3f}) val {u3([vr.val(r) for r in rr])} wide-grid change {f4(wide_delta)}")
    k20 = {k: v for k, v in a_rows.items() if "|20|" in k}
    print(f"  k = 20: thresholds other than 0.5 in {sum(any(t != 0.5 for t in v['thresholds']) for v in k20.values())} of {len(k20)} arms; "
          f"wider grid takes another threshold in {sum(v['thresholds'] != v['thresholds_wide'] for v in k20.values())}")
    for test in vr.TESTS:
        m = {k.split('|', 2)[2]: mean(v["marked"]) for k, v in k20.items() if k.startswith(test)}
        print(f"  {test} k = 20 marked share by arm (labelled {k20[test + '|20|first|scratch']['labelled']:.3f}): " + ", ".join(f"{a} {x:.3f}" for a, x in m.items()))
    out["A"] = a_rows

    # ---------------- B ----------------
    print("\nB. PER IMAGE AND PER DRAW (a minus b on the validation part)")
    b_out = {}
    for test in vr.TESTS:
        for k in (20, 1):
            pairs = []
            for s in vr.STARTS[test]:
                pairs.append((f"first test: {s} (0.0003) minus scratch (0.002)", recs("first", test, k, s), recs("first", test, k, "scratch")))
                pairs.append((f"RATE: {s} (0.002) minus scratch (0.002)", recs("rate", test, k, s), recs("base", test, k, "scratch")))
                pairs.append((f"RATE minus first test, {s}", recs("rate", test, k, s), recs("first", test, k, s)))
                if (test, k) == ("rose1_svc", 20):
                    pairs.append((f"LONG: {s} (0.0003) minus LONG scratch (0.002)", recs("long", test, k, s), recs("long", test, k, "scratch")))
                    pairs.append((f"LONG minus first test, {s}", recs("long", test, k, s), recs("first", test, k, s)))
                if k == 20:
                    pairs.append((f"equal low rate: first test's {s} (0.0003) minus SLOW scratch (0.0003)", recs("first", test, k, s), recs("slow", test, k, "scratch")))
            if k == 20:
                pairs.append(("SLOW scratch (0.0003) minus base scratch (0.002)", recs("slow", test, k, "scratch"), recs("base", test, k, "scratch")))
            if (test, k) == ("rose1_svc", 20):
                pairs.append(("LONG scratch minus base scratch", recs("long", test, k, "scratch"), recs("base", test, k, "scratch")))
            print(f"  {test}, k = {k}")
            for name, a, b in pairs:
                p = per_image(a, b)
                b_out[f"{test}|{k}|{name}"] = p
                print(f"    {name:74s} {p['mean']:+.4f} ({f4(p['per_draw'])}); positive in {p['positive_of_all'][0]:2d} of {p['positive_of_all'][1]}; "
                      f"without one image {p['without_one_image'][0]:+.4f} to {p['without_one_image'][1]:+.4f}; without one draw {p['without_one_draw'][0]:+.4f} to {p['without_one_draw'][1]:+.4f}")
    out["B"] = b_out

    # ---------------- C and D ----------------
    print("\nC. START x RATE at k = 20 (per draw: all four runs of a draw have the same images, seed and windows)")
    c_out = {}
    for test in vr.TESTS:
        base, slow = recs("base", test, 20, "scratch"), recs("slow", test, 20, "scratch")
        rate_scratch = [vr.val(x) - vr.val(y) for x, y in zip(base, slow)]
        print(f"  {test}: what the higher rate (0.002 instead of 0.0003) does to training from scratch: {mean(rate_scratch):+.4f} ({f4(rate_scratch)})")
        for s in vr.STARTS[test]:
            lo, hi = recs("first", test, 20, s), recs("rate", test, 20, s)
            rate_start = [vr.val(x) - vr.val(y) for x, y in zip(hi, lo)]
            inter = [a - b for a, b in zip(rate_start, rate_scratch)]
            start_low = [vr.val(x) - vr.val(y) for x, y in zip(lo, slow)]
            start_high = [vr.val(x) - vr.val(y) for x, y in zip(hi, base)]
            r_inter, why = vr.reading(inter, [((vr.val(x, True) - vr.val(y, True)) - (vr.val(p, True) - vr.val(q, True))) for x, y, p, q in zip(hi, lo, base, slow)])
            c_out[f"{test}|{s}"] = {"rate_effect_on_scratch": rate_scratch, "rate_effect_on_the_start": rate_start, "interaction": inter, "interaction_mean": mean(inter), "interaction_sd": sd(inter),
                                    "interaction_reading_by_the_rule": r_inter, "start_minus_scratch_at_0.0003": start_low, "start_minus_scratch_at_0.002": start_high}
            print(f"    {s:17s} the same rate change does to the start: {mean(rate_start):+.4f} ({f4(rate_start)}); start gains MORE than scratch by {mean(inter):+.4f} +- {sd(inter):.4f} ({f4(inter)}) -> {r_inter}"
                  f" | start minus scratch at 0.0003: {mean(start_low):+.4f}, at 0.002: {mean(start_high):+.4f}")
    out["C"] = c_out
    print("\nD. LONG (ROSE-1 superficial, k = 20): what four times the steps do")
    base, long_s = recs("base", "rose1_svc", 20, "scratch"), recs("long", "rose1_svc", 20, "scratch")
    steps_scratch = [vr.val(x) - vr.val(y) for x, y in zip(long_s, base)]
    print(f"  to training from scratch (0.002): {mean(steps_scratch):+.4f} ({f4(steps_scratch)})")
    d_out = {"scratch": steps_scratch}
    for s in vr.STARTS["rose1_svc"]:
        lo, hi = recs("first", "rose1_svc", 20, s), recs("long", "rose1_svc", 20, s)
        g = [vr.val(x) - vr.val(y) for x, y in zip(hi, lo)]
        inter = [a - b for a, b in zip(g, steps_scratch)]
        d_out[s] = {"gain": g, "more_than_scratch": inter}
        print(f"    {s:17s} (0.0003): {mean(g):+.4f} ({f4(g)}); MORE than scratch by {mean(inter):+.4f} +- {sd(inter):.4f} ({f4(inter)})")
    out["D"] = d_out

    # ---------------- E ----------------
    print("\nE. THE CONTROL (SLOW minus base, from scratch) beside what the first test read as the cost of a start (start at 0.0003 minus scratch at 0.002)")
    e_out = {}
    for test in vr.TESTS:
        p = b_out[f"{test}|20|SLOW scratch (0.0003) minus base scratch (0.002)"]
        deficits = {s: mean([vr.val(x) - vr.val(y) for x, y in zip(recs("first", test, 20, s), recs("first", test, 20, "scratch"))]) for s in vr.STARTS[test]}
        slow_d = vr.difference(recs("slow", test, 20, "scratch"), recs("base", test, 20, "scratch"))
        e_out[test] = {"slow_minus_base": slow_d["per_draw"], "mean": slow_d["mean"], "sd": slow_d["sd"], "wide_mean": slow_d["wide_mean"], "reading": slow_d["reading"], "why": slow_d["why"],
                       "short_of_the_floor_by": vr.FLOOR - abs(slow_d["mean"]), "first_tests_deficits": deficits, "per_image": p,
                       "fit_per_draw": slow_d["fit_per_draw"], "loss_per_draw": slow_d["loss_per_draw"]}
        print(f"  {test}: SLOW minus base {slow_d['mean']:+.5f} +- {slow_d['sd']:.5f} ({f4(slow_d['per_draw'])}) -> {slow_d['reading']} [{slow_d['why']}]; short of the floor by {vr.FLOOR - abs(slow_d['mean']):.5f}; "
              f"negative on {p['positive_of_all'][1] - p['positive_of_all'][0]} of {p['positive_of_all'][1]} image-draws; without one image {p['without_one_image'][0]:+.4f} to {p['without_one_image'][1]:+.4f}; "
              f"fit {f4(slow_d['fit_per_draw'])}; end loss {f4(slow_d['loss_per_draw'])}")
        print(f"     the first test's deficits of the starts: " + ", ".join(f"{s} {v:+.4f}" for s, v in deficits.items()))
    out["E"] = e_out

    # ---------------- F ----------------
    print("\nF. THE LOSS OVER THE RUN, paired step by step (same draw, same seed, same windows); mean of each tenth of the steps")

    def tenths(v: list[float]) -> list[float]:
        n = len(v) // 10
        return [mean(v[i * n:(i + 1) * n]) for i in range(10)]

    f_out = {}
    a, b = second[("base", "rose1_svc", 20, 0, "g1s_units_svc")]["losses"], second[("base", "rose1_svc", 20, 0, "scratch")]["losses"]
    diff = [x - y for x, y in zip(a, b)]
    t = tenths(diff)
    win = 50
    run = [mean(diff[i:i + win]) for i in range(0, len(diff) - win + 1)]
    first_cross = next((i + win for i, x in enumerate(run) if x > 0), None)
    stays = next((i + win for i in range(len(run)) if all(x > 0 for x in run[i:])), None)
    f_out["rose1_svc k20 d0: g1s_units_svc (0.0003) minus scratch (0.002), first test's constants"] = {"tenths": t, "first_step_at_which_a_50_step_mean_is_above_0": first_cross, "step_from_which_every_50_step_mean_is_above_0": stays}
    print(f"  ROSE-1 superficial k = 20 draw 0, g1s_units_svc at 0.0003 minus scratch at 0.002 (the first test's constants): {' '.join(f'{x:+.3f}' for x in t)}")
    print(f"     the saved network's 50-step mean loss is first above that of scratch at step {first_cross}, and stays above from step {stays}")
    for test in vr.TESTS:
        for who, s in [("rate", x) for x in vr.STARTS[test]] + ([("long", x) for x in vr.STARTS[test]] if test == "rose1_svc" else []):
            sc = "long" if who == "long" else "base"
            dd = []
            for d in DRAWS:
                x, y = second[(who, test, 20, d, s)]["losses"], second[(sc, test, 20, d, "scratch")]["losses"]
                dd.append(tenths([p - q for p, q in zip(x, y)]))
            t = [mean([dd[d][i] for d in DRAWS]) for i in range(10)]
            f_out[f"{test} k20 {who} {s} minus scratch"] = t
            print(f"  {test:10s} k = 20 {who.upper():4s} {s:17s} minus scratch of the variant: {' '.join(f'{x:+.3f}' for x in t)}")
    for test in vr.TESTS:
        dd = []
        for d in DRAWS:
            x, y = second[("slow", test, 20, d, "scratch")]["losses"], second[("base", test, 20, d, "scratch")]["losses"]
            dd.append(tenths([p - q for p, q in zip(x, y)]))
        t = [mean([dd[d][i] for d in DRAWS]) for i in range(10)]
        f_out[f"{test} k20 slow scratch minus base scratch"] = t
        print(f"  {test:10s} k = 20 SLOW scratch minus base scratch:                 {' '.join(f'{x:+.3f}' for x in t)}")
    flat = {}
    for key in (("base", "rose1_svc", 20, 0, "scratch"), ("base", "rose1_svc", 20, 0, "g1s_units_svc"), ("base", "giarratano", 1, 0, "kreitner")):
        ls = second[key]["losses"]
        fifth = len(ls) // 5
        fifths = [mean(ls[i * fifth:(i + 1) * fifth]) for i in range(5)]
        flat["__".join(map(str, key))] = fifths
        print(f"  planted {key}: mean loss of each fifth {' '.join(f'{x:.3f}' for x in fifths)}")
    f_out["planted_fifths"] = flat
    out["F"] = f_out

    # ---------------- G ----------------
    print("\nG. SIGN COUNTS")
    g_out = {}
    n_up, n_loss_lower, n_fit_better_starts, fit_worse = 0, 0, 0, []
    for test in vr.TESTS:
        for s in vr.STARTS[test]:
            hi, lo, sc = recs("rate", test, 20, s), recs("first", test, 20, s), recs("base", test, 20, "scratch")
            n_up += sum(vr.val(x) > vr.val(y) for x, y in zip(hi, lo))
            n_loss_lower += sum(x["loss_last"] < y["loss_last"] for x, y in zip(hi, sc))
            fit = [x["select_score"] - y["select_score"] for x, y in zip(hi, sc)]
            if all(f < 0 for f in fit):
                fit_worse.append(f"{test} {s} ({mean(fit):+.4f})")
            if mean(fit) > 0:
                n_fit_better_starts += 1
    g_out["k20_rate_above_its_own_run_at_0.0003"] = f"{n_up} of 24 draws"
    g_out["k20_rate_end_loss_lower_than_scratch"] = f"{n_loss_lower} of 24 draws"
    g_out["k20_rate_starts_that_fit_their_training_images_better_in_the_mean"] = f"{n_fit_better_starts} of 8"
    g_out["k20_rate_starts_lower_on_their_training_images_in_every_draw"] = fit_worse
    lw = []
    for s in vr.STARTS["rose1_svc"]:
        hi, sc = recs("long", "rose1_svc", 20, s), recs("long", "rose1_svc", 20, "scratch")
        lw.append((s, all(x["loss_last"] > y["loss_last"] for x, y in zip(hi, sc)), all(x["select_score"] < y["select_score"] for x, y in zip(hi, sc))))
    g_out["long_higher_end_loss_and_lower_fit_in_every_draw"] = lw
    for k_, v_ in g_out.items():
        print(f"  {k_}: {v_}")
    out["G"] = g_out

    # ---------------- H ----------------
    print("\nH. THE 23 ROWS OF THE BUILDER'S SUMMARY (summary_rows.json) against my numbers")
    rows = json.loads((vc.BUILD / "summary_rows.json").read_text())
    tag = {"null set": "nullcurves", "earlier simulator": "kreitner", "g1s_units_svc": "g1s_units_svc", "r2_units_all_svc": "r2_units_all_svc", "g1_units_svc": "g1_units_svc",
           "g1_sprouts_svc": "g1_sprouts_svc", "from scratch": "scratch"}
    num = re.compile(r"(?<![\d.])[+-]?\d\.\d{3}(?!\d)")

    def numbers_in(text: str) -> list[str]:
        text = re.sub(r"(at|base:|control:|steps at) 0\.\d+", "", text)
        text = re.sub(r"floor of 0\.010(: -?0\.\d+)?", "", text)
        text = re.sub(r"\(0\.002, 4 x steps\)", "", text)
        return num.findall(text)

    def fmt(v: float, sign: bool = False) -> str:
        return f"{v:+.3f}" if sign else f"{v:.3f}"

    def cell_numbers(rr: list[dict]) -> list[str]:
        v = [vr.val(r) for r in rr]
        return [fmt(mean(v)), fmt(sd(v))] + [fmt(x) for x in v]

    def diff_numbers(a: list[dict], b: list[dict], per_draw: bool) -> list[str]:
        d = [vr.val(x) - vr.val(y) for x, y in zip(a, b)]
        return [fmt(mean(d), True), fmt(sd(d))] + ([fmt(x, True) for x in d] if per_draw else [])

    bad = []
    for i, row in enumerate(rows):
        test = "rose1_svc" if row["test"].startswith("ROSE-1") else "giarratano"
        k = int(row["k"])
        init = next(v for key, v in tag.items() if row["start"].startswith(key))
        variant = "rate" if "variant RATE" in row["start"] else "long" if "variant LONG" in row["start"] else "slow"
        mine = {}
        if init == "scratch":
            a, b = recs(variant, test, k, "scratch"), recs("base", test, k, "scratch")
            d = vr.difference(a, b)
            mine["first_test"] = cell_numbers(recs("first", test, k, "scratch"))
            mine["this_test"] = cell_numbers(a)
            mine["from_scratch"] = cell_numbers(b)
            mine["minus_scratch_reads"] = diff_numbers(a, b, True) + [fmt(d["loss_mean"], True), fmt(d["fit_mean"], True)]
            reading = d["reading"]
        else:
            sc = recs("long" if variant == "long" else "base", test, k, "scratch")
            a, f1 = recs(variant, test, k, init), recs("first", test, k, init)
            d = vr.difference(a, sc)
            mine["first_test"] = cell_numbers(f1) + diff_numbers(f1, recs("first", test, k, "scratch"), False)
            mine["this_test"] = cell_numbers(a) + diff_numbers(a, f1, False)
            mine["from_scratch"] = cell_numbers(sc)
            mine["minus_scratch_reads"] = diff_numbers(a, sc, True) + [fmt(d["loss_mean"], True), fmt(d["fit_mean"], True)]
            reading = d["reading"]
        ok = True
        for field, want in mine.items():
            got = numbers_in(row[field])
            if got != want:
                ok = False
                bad.append(f"row {i} ({test} k{k} {variant} {init}) {field}: theirs {got}, mine {want}")
        theirs_reading = re.search(r"-> (\w+)", row["minus_scratch_reads"]).group(1)
        if theirs_reading != reading:
            ok = False
            bad.append(f"row {i} reading: theirs {theirs_reading}, mine {reading}")
    print(f"  rows whose every number and reading are mine: {len(rows) - len({b.split(' ')[1] for b in bad})} of {len(rows)}")
    for b in bad:
        print("   ", b)
    out["H"] = {"rows": len(rows), "differences": bad}
    (OUT / "break.json").write_text(json.dumps(out, indent=1))
    print("\nwritten:", OUT / "break.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
