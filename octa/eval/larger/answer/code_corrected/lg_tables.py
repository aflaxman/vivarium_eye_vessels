"""E35: the table maker. It reads the records of runs/ and prints every number and EVERY WORD of the rules of reading
(addendum, section 4: R1 to R6 and the marks). No PyTorch. It writes its own SHA-256 into its output.

    ( nice -n 15 PY -I -B code/lg_tables.py )        writes ../results.json and ../results.md (the queue calls it after every block)

Nobody chooses a word afterwards: a word is what the rule gives on the records that are there, and where cells are
missing the rule gives no word ('not read') and says which. No composite, and no number across rates or sizes other
than those the rules name. A record made under another addendum is refused, not pooled.

    S(n, a, v, d)   mean Dice over the ten validation eyes of the cell of network n, start a, variant v, draw d, at the
                    threshold of the harness's rule on its own grid; formed from the kept counts of the record and held
                    against the record's own mean
    marks           the same rule with S read at the wider grid's threshold (OTHER WORD ON THE WIDER GRID), at each run's
                    best threshold of the 103 kept ones on the scored eyes (OTHER WORD AT EACH RUN'S BEST THRESHOLD), and
                    ten times without one validation eye (THIN, NEAR). They stand beside a word and decide nothing.
Where the words of a rule leave more than one reading, the reading taken is the one of the addendum's section 10.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import lg_counts  # noqa: E402

TEST = "octa500_3m"
NOT_READ = "not read: fewer than three whole draws of the labelled images have every cell this number needs"
KINDS_SENTENCE = "one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270"
NO_LABEL_SENTENCE = "the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size"
SLOW_SENTENCE = "AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003"
FOUR_TIMES = "Four times the steps were not run"


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def mean(xs: list[float]) -> float:
    return float(sum(xs) / len(xs))


def sd(xs: list[float]) -> float:
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def interval(xs: list[float], t: dict) -> dict | None:
    """Mean, standard deviation (n - 1) and the half width t s / root n of a 95 % interval, the draw (or the start) as the unit."""
    n = len(xs)
    if str(n) not in t:
        return None
    m, s = mean(xs), sd(xs)
    h = float(t[str(n)]) * s / math.sqrt(n)
    return {"n": n, "values": xs, "mean": m, "sd": s, "t": float(t[str(n)]), "half_width": h, "low": m - h, "high": m + h}


class Records:
    """The records of runs/, each made under the addendum that lies there now."""

    def __init__(self, plan: dict, sha: str) -> None:
        self.plan, self.sha, self.recs = plan, sha, {}
        for p in sorted(fd_paths.RUNS.glob(fd_plan.PREFIX + "*.json")):
            rec = json.loads(p.read_text())
            if rec.get("addendum_sha256") != sha:
                raise ValueError(f"the record {p.name} was made under another addendum ({rec.get('addendum_sha256')}): records of two sets of rules are not pooled")
            self.recs[p.stem] = rec
        self.cache: dict = {}

    def cell(self, net: str, init: str, variant: str, draw: int) -> dict | None:
        return self.recs.get(fd_plan.record_name({"variant": variant, "test": TEST, "net": net, "k": self.plan["k"], "draw": draw, "init": init}))

    def zero(self, net: str, init: str) -> dict | None:
        return self.recs.get(fd_plan.zero_name(TEST, net, init))

    def getter(self, mode: str, leave_out: str | None = None):  # noqa: ANN201
        """S(net, start, variant, draw) in one of three readings; None where the cell has no record."""

        def S(net: str, init: str, variant: str, draw: int) -> float | None:
            key = (mode, leave_out, net, init, variant, draw)
            if key not in self.cache:
                rec = self.cell(net, init, variant, draw)
                if rec is None:
                    self.cache[key] = None
                else:
                    c = {"thresholds": rec["counts"]["thresholds"], "images": rec["counts"]["scored"]}
                    if mode == "rule":
                        self.cache[key] = lg_counts.mean_dice_at(c, rec["threshold"], leave_out)
                    elif mode == "wider":
                        self.cache[key] = lg_counts.mean_dice_at(c, rec["wider_grid"]["threshold"], leave_out)
                    else:  # each run's best threshold of the kept ones, on the scored eyes themselves: a bound, never a reading
                        self.cache[key] = lg_counts.mean_dice_at(c, lg_counts.best(c)[0], leave_out)
            return self.cache[key]

        return S


def avg(S, net: str, inits: list[str], variant: str, d: int) -> float | None:  # noqa: ANN001
    vals = [S(net, i, variant, d) for i in inits]
    return None if any(v is None for v in vals) else mean(vals)


def q1_draws(S, rd: dict) -> list[int]:  # noqa: ANN001
    """The draws that count for R1 and R2: every from-scratch and project cell at 0.002 is there at BOTH sizes."""
    need = [(n, i) for n in (rd["small"], rd["wider"]) for i in rd["scratch_starts"] + rd["project_starts"]]
    return [d for d in rd["q1_draws"] if all(S(n, i, "fast", d) is not None for n, i in need)]


def gain(S, rd: dict, net: str, d: int, variant: str = "fast") -> float:  # noqa: ANN001
    return avg(S, net, rd["project_starts"], variant, d) - avg(S, net, rd["scratch_starts"], variant, d)


def r6(S, rd: dict, net: str) -> dict:  # noqa: ANN001
    """Is training from scratch trained out at 0.002? E(n) = mean over draws 0 to 2 of S(scratch, fastlong) - S(scratch, fast)."""
    draws = [d for d in rd["q2_draws"] if S(net, "scratch", "fastlong", d) is not None and S(net, "scratch", "fast", d) is not None]
    if len(draws) < 3:
        return {"word": None, "why": NOT_READ, "draws": draws, "positive": False}
    per = [S(net, "scratch", "fastlong", d) - S(net, "scratch", "fast", d) for d in draws]
    e = mean(per)
    out = abs(e) < rd["trained_out_below"]
    return {"word": "trained out to within half a point" if out else f"AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY {e:+.4f}", "E": e, "per_draw": per, "draws": draws,
            "trained_out": out, "positive": not out, "beside": FOUR_TIMES}


def r1(S, rd: dict, net: str) -> dict:  # noqa: ANN001
    """The gain at one size, at 0.002."""
    draws = q1_draws(S, rd)
    iv = interval([gain(S, rd, net, d) for d in draws], rd["t"]) if len(draws) >= 3 else None
    if iv is None:
        return {"word": None, "why": NOT_READ, "draws": draws, "positive": False}
    m, floor = iv["mean"], rd["floor"]
    word = "gain" if iv["low"] > 0 and m >= floor else "cost" if iv["high"] < 0 and m <= -floor else "no gain or cost shown"
    d2 = [d for d in rd["q2_draws"] if d in draws and S(net, "scratch", "fastlong", d) is not None]
    g2 = mean([avg(S, net, rd["project_starts"], "fast", d) - S(net, "scratch", "fastlong", d) for d in d2]) if len(d2) >= 3 else None
    if word == "gain" and g2 is not None and g2 < floor:
        word = "a gain over training from scratch at the same steps that twice the steps close"
    dc = [d for d in rd["q2_draws"] if d in draws and avg(S, net, rd["curve_starts"], "fast", d) is not None]
    curves = [avg(S, net, rd["curve_starts"], "fast", d) - avg(S, net, rd["scratch_starts"], "fast", d) for d in dc]
    e = r6(S, rd, net)
    return {"word": word, "positive": word != "no gain or cost shown", "draws": draws, **iv, "G2_against_scratch_with_twice_the_steps": g2, "G2_draws": d2,
            "carries": None if e["word"] is None or e["trained_out"] else e["word"],
            "the_curves_gain_against_the_same_from_scratch_runs_printed_and_no_second_finding": {"draws": dc, "per_draw": curves, "mean": mean(curves) if curves else None},
            "note": "the four starts against the same from-scratch runs are ONE finding"}


def r2(S, rd: dict) -> dict:  # noqa: ANN001
    """Q1: DD(d) = G(wider, d) - G(small, d)."""
    draws = q1_draws(S, rd)
    small, wider, floor = rd["small"], rd["wider"], rd["floor"]
    iv = interval([gain(S, rd, wider, d) - gain(S, rd, small, d) for d in draws], rd["t"]) if len(draws) >= 3 else None
    if iv is None:
        return {"word": None, "why": NOT_READ, "draws": draws, "positive": False}
    m, h = iv["mean"], iv["half_width"]
    word = "worth more with the wider network" if iv["low"] > 0 and m >= floor else "worth less with the wider network" if iv["high"] < 0 and m <= -floor else "no change of the gain shown"
    ew, es = r6(S, rd, wider), r6(S, rd, small)
    e_diff = None if ew["word"] is None or es["word"] is None else ew["E"] - es["E"]
    if word != "no change of the gain shown" and e_diff is not None and abs(e_diff) >= abs(m) / 2.0:
        word = "the gain changes with the size, and so does what twice the steps give training from scratch: not told apart"
    out = {"word": word, "positive": word != "no change of the gain shown", "draws": draws, **iv, "E_wider_minus_E_small": e_diff}
    if word == "no change of the gain shown":
        out["sentence"] = f"this design could tell a change of {max(h, floor):.4f} from none"
        out["a_change_of_a_point_or_more_is_excluded"] = bool(abs(m) + h < floor)
    beside: dict = {}
    for name, part in (("draws 0 to 2 alone", [d for d in draws if d in (0, 1, 2)]), ("draws 3 to 5 alone (the labelled images no experiment has used)", [d for d in draws if d in (3, 4, 5)])):
        beside[name] = interval([gain(S, rd, wider, d) - gain(S, rd, small, d) for d in part], rd["t"])
    scr = rd["scratch_starts"]
    beside["each start by itself (agreeing counts are not confirmations)"] = {
        a: mean([(S(wider, a, "fast", d) - avg(S, wider, scr, "fast", d)) - (S(small, a, "fast", d) - avg(S, small, scr, "fast", d)) for d in draws]) for a in rd["project_starts"]}
    beside["each initialisation by itself (agreeing counts are not confirmations)"] = {
        i: mean([(avg(S, wider, rd["project_starts"], "fast", d) - S(wider, i, "fast", d)) - (avg(S, small, rd["project_starts"], "fast", d) - S(small, i, "fast", d)) for d in draws]) for i in scr}
    need = [(n, i) for n in (small, wider) for i in scr + rd["project_starts"]]
    ds = [d for d in rd["q2_draws"] if all(S(n, i, "slow", d) is not None for n, i in need)]
    beside["DD at 0.0003 on draws 0 to 2 (no word)"] = {"sentence": SLOW_SENTENCE, "draws": ds,
                                                        "interval": interval([gain(S, rd, wider, d, "slow") - gain(S, rd, small, d, "slow") for d in ds], rd["t"]) if len(ds) >= 3 else None}
    out["printed_beside_and_deciding_nothing"] = beside
    return out


def r3(S, rd: dict, kind: str, net: str, variant: str, draws_asked: list[int]) -> dict:  # noqa: ANN001
    """Two draws of one set: the second draw's two trainings minus the first draw's two, per draw of the labelled images."""
    first, second = rd["kinds"][kind]
    names = [f"{x}_s{s}" for x in (first, second) for s in (0, 1)]
    draws = [d for d in draws_asked if all(S(net, a, variant, d) is not None for a in names)]
    iv = interval([avg(S, net, [f"{second}_s0", f"{second}_s1"], variant, d) - avg(S, net, [f"{first}_s0", f"{first}_s1"], variant, d) for d in draws], rd["t"]) if len(draws) >= 3 else None
    if iv is None:
        return {"word": None, "why": NOT_READ, "draws": draws, "positive": False}
    by_seed = [mean([S(net, f"{second}_s{s}", variant, d) - S(net, f"{first}_s{s}", variant, d) for d in draws]) for s in (0, 1)]
    differ = abs(iv["mean"]) > iv["half_width"] and abs(iv["mean"]) >= rd["floor"] and by_seed[0] * by_seed[1] > 0
    out = {"word": "the draws differ" if differ else "no difference shown between the draws", "positive": bool(differ), "draws": draws, **iv, "seed_by_seed": by_seed,
           "what": f"{second} minus {first}"}
    if not differ:
        out["resolves"] = max(iv["half_width"], rd["floor"])
    return out


def kinds_per_draw(S, rd: dict, net: str, variant: str, d: int) -> float | None:  # noqa: ANN001
    p, c = avg(S, net, rd["project_starts"], variant, d), avg(S, net, rd["curve_starts"], variant, d)
    return None if p is None or c is None else p - c


def r4(S, rd: dict, net: str, variant: str) -> dict:  # noqa: ANN001
    """Q2 at one size and rate: this project's kind against random curves, one set against one set."""
    draws = [d for d in rd["q2_draws"] if kinds_per_draw(S, rd, net, variant, d) is not None]
    if len(draws) < 3:
        return {"word": None, "why": NOT_READ, "draws": draws, "positive": False, "differ": False}
    (u, n), (c1, c2) = rd["kinds"]["project"], rd["kinds"]["curves"]

    def m(x: str, seeds: tuple = (0, 1)) -> float:
        return mean([S(net, f"{x}_s{s}", variant, d) for s in seeds for d in draws])

    def across(seeds: tuple = (0, 1)) -> dict:
        return {f"{a} minus {b}": m(a, seeds) - m(b, seeds) for a in (u, n) for b in (c1, c2)}

    w_p, w_c, ac = m(n) - m(u), m(c2) - m(c1), across()
    big_d = mean(list(ac.values()))
    iv = interval([kinds_per_draw(S, rd, net, variant, d) for d in draws], rd["t"])
    d_seed = [mean(list(across((s,)).values())) for s in (0, 1)]
    cond = {"1 the four across have one sign": all(v > 0 for v in ac.values()) or all(v < 0 for v in ac.values()),
            "2 the smallest of them is larger than both |w_P| and |w_C|": min(abs(v) for v in ac.values()) > max(abs(w_p), abs(w_c)),
            "3 |D| >= 0.010": abs(big_d) >= rd["floor"], "4 |D| > h_K": abs(big_d) > iv["half_width"],
            "5 D has that sign with seed 0 alone and with seed 1 alone": d_seed[0] * big_d > 0 and d_seed[1] * big_d > 0}
    differ = all(cond.values())
    word = (f"the kinds differ at that rate (this project's {'above' if big_d > 0 else 'below'})" if differ else "no difference shown between the kinds at that rate")
    out = {"word": word, "positive": bool(differ), "differ": bool(differ), "sign": (1 if big_d > 0 else -1), "draws": draws, "set_means": {x: m(x) for x in (u, n, c1, c2)},
           "w_P": w_p, "w_C": w_c, "across": ac, "D": big_d, "h_K": iv["half_width"], "P_minus_C_per_draw": iv["values"], "D_with_seed_0_alone": d_seed[0], "D_with_seed_1_alone": d_seed[1],
           "conditions": cond, "sentence": KINDS_SENTENCE}
    if not differ:
        out["resolves"] = max(abs(w_p), abs(w_c), iv["half_width"], rd["floor"])
    return out


def r4_size(fast: dict, slow: dict) -> dict:
    """After five labels, at a size: both rates."""
    if fast["word"] is None or slow["word"] is None:
        return {"word": None, "why": "a rate is not read"}
    if fast["differ"] and slow["differ"] and fast["sign"] == slow["sign"]:
        word = "the kinds differ"
    elif fast["differ"] or slow["differ"]:
        word = "it depends on the rate"
    else:
        word = "no difference shown between the kinds"
    return {"word": word, "D_at_0.002": fast["D"], "D_at_0.0003": slow["D"], "sentence": KINDS_SENTENCE}


def r4_sizes(S, rd: dict, variant: str) -> dict:  # noqa: ANN001
    """D(wider) - D(small) at one rate, with its interval over the three draws."""
    small, wider = rd["small"], rd["wider"]
    draws = [d for d in rd["q2_draws"] if kinds_per_draw(S, rd, small, variant, d) is not None and kinds_per_draw(S, rd, wider, variant, d) is not None]
    if len(draws) < 3:
        return {"word": None, "why": NOT_READ, "draws": draws, "positive": False}
    iv = interval([kinds_per_draw(S, rd, wider, variant, d) - kinds_per_draw(S, rd, small, variant, d) for d in draws], rd["t"])
    inside = [abs(r4(S, rd, n, variant)[w]) for n in (small, wider) for w in ("w_P", "w_C")]
    m = iv["mean"]
    worded = abs(m) >= rd["floor"] and abs(m) > iv["half_width"] and abs(m) > max(inside)
    word = (f"the difference between the kinds is {'larger' if m > 0 else 'smaller'} with the wider network at that rate" if worded
            else "no change of the difference between the kinds shown with the wider network at that rate")
    return {"word": word, "positive": bool(worded), "draws": draws, **iv, "the_four_differences_inside_a_kind_at_the_two_sizes": inside,
            **({} if worded else {"resolves": max(iv["half_width"], rd["floor"], max(inside))}),
            "what": "D(wider) - D(small), D being this project's kind minus the curves'; no word unless it is 0.010 or more, its interval excludes zero and it is larger than each difference inside a kind",
            "sentence": KINDS_SENTENCE}


def r5(R: Records, rd: dict) -> dict:
    """No label: the eight networks of each size at their own threshold (reading 1) and at the threshold from the 140 real training eyes (reading 2)."""
    out: dict = {"sentence": NO_LABEL_SENTENCE}
    vals: dict = {}
    for net in (rd["small"], rd["wider"]):
        recs = {a: R.zero(net, a) for a in rd["project_starts"] + rd["curve_starts"]}
        if any(v is None for v in recs.values()):
            out[net] = {"word": None, "why": "a reading with no label has no record", "missing": [a for a, v in recs.items() if v is None]}
            continue
        v1 = {a: r["summary"]["dice"]["mean"] for a, r in recs.items()}
        v2 = {a: r["reading_2"]["summary"]["dice"]["mean"] for a, r in recs.items()}
        vals[net] = (v1, v2)
        gaps = [min(v[a] for a in rd["project_starts"]) - max(v[a] for a in rd["curve_starts"]) for v in (v1, v2)]
        apart = all(g >= rd["floor"] for g in gaps)
        eyes = recs[rd["project_starts"][0]]["scored_ids"]
        loo = []
        for sid in eyes:  # the same gap without one validation eye, reading 1 (printed; decides nothing)
            w = {a: lg_counts.mean_dice_at({"thresholds": r["counts"]["thresholds"], "images": r["counts"]["scored"]}, r["threshold"], sid) for a, r in recs.items()}
            loo.append(min(w[a] for a in rd["project_starts"]) - max(w[a] for a in rd["curve_starts"]))
        out[net] = {"word": "stands apart from random curves with no label at that size" if apart else "not shown to stand apart from random curves with no label at that size",
                    "own_threshold": v1, "threshold_from_the_140_training_eyes": v2, "thresholds": {a: [r["threshold"], r["reading_2"]["threshold"]] for a, r in recs.items()},
                    "lowest_of_this_projects_four_minus_highest_of_the_curves_four": {"own_threshold": gaps[0], "threshold_from_the_140_training_eyes": gaps[1]},
                    "that_gap_without_one_validation_eye_own_threshold": [min(loo), max(loo)]}
    if len(vals) == 2:
        ivs = [interval([vals[rd["wider"]][i][a] - vals[rd["small"]][i][a] for a in rd["project_starts"]], rd["t"]) for i in (0, 1)]
        moved = all(abs(iv["mean"]) >= rd["floor"] and abs(iv["mean"]) > iv["half_width"] for iv in ivs) and ivs[0]["mean"] * ivs[1]["mean"] > 0
        out["wider_minus_small"] = {"word": f"scores {'higher' if ivs[0]['mean'] > 0 else 'lower'} with no label" if moved else "no change with size shown with no label",
                                    "own_threshold": ivs[0], "threshold_from_the_140_training_eyes": ivs[1], "unit": "the four starts of this project's kind (t = 3.182)"}
    return out


def _w(r: dict):  # noqa: ANN202
    """CORRECTION OF THE ANSWER STAGE (E35, larger/answer): the word of a rule WITHOUT the number that the carried sentence of
    R6 holds. The marks compare outcomes; with the number inside the word every reading whose E differs in its fourth
    decimal counted as 'another word'."""
    w = r.get("word")
    return re.sub(r"MOVE BY [+-]\d+\.\d+$", "MOVE BY E", w) if isinstance(w, str) else w


def with_marks(fn, R: Records, eyes: list[str]) -> dict:  # noqa: ANN001
    """A rule's word on the harness's grid, and the marks that stand beside it and decide nothing."""
    base = fn(R.getter("rule"))
    if base.get("word") is None and "positive" not in base:
        return base
    wide, best = fn(R.getter("wider")), fn(R.getter("best"))
    loo = [fn(R.getter("rule", sid)) for sid in eyes]
    marks = []
    if _w(wide) != _w(base):
        marks.append("OTHER WORD ON THE WIDER GRID")
    if _w(best) != _w(base):
        marks.append("OTHER WORD AT EACH RUN'S BEST THRESHOLD")
    if base.get("positive") and any(_w(x) != _w(base) for x in loo):
        marks.append("THIN")
    if not base.get("positive") and any(x.get("positive") for x in loo):
        marks.append("NEAR")
    base.update(marks=marks, word_on_the_wider_grid=wide.get("word"), word_at_each_runs_best_threshold=best.get("word"), words_without_one_validation_eye=[x.get("word") for x in loo],
                mean_on_the_wider_grid=wide.get("mean", wide.get("D", wide.get("E"))), mean_at_each_runs_best_threshold=best.get("mean", best.get("D", best.get("E"))))
    return base


def cell_rows(R: Records, plan: dict) -> list[dict]:
    rows = []
    for job in fd_plan.jobs(plan):
        if job["kind"] != "few":
            continue
        rec = R.cell(job["net"], job["init"], job["variant"], job["draw"])
        if rec is None:
            continue
        c = {"thresholds": rec["counts"]["thresholds"], "images": rec["counts"]["scored"]}
        tr = {"thresholds": rec["counts"]["thresholds"], "images": rec["counts"]["trained"]}
        s_rule = lg_counts.mean_dice_at(c, rec["threshold"])
        best_thr, s_best = lg_counts.best(c)
        i = lg_counts.index_of(tr, rec["threshold"])
        again = rec.get("made_again")
        rows.append({"net": job["net"], "variant": job["variant"], "init": job["init"], "draw": job["draw"], "block": job["counted_in"].split(":")[0], "S": s_rule,
                     "S_is_the_records_mean": abs(s_rule - rec["summary"]["dice"]["mean"]) <= 1e-12, "threshold": rec["threshold"],
                     "S_on_the_wider_grid": lg_counts.mean_dice_at(c, rec["wider_grid"]["threshold"]), "threshold_on_the_wider_grid": rec["wider_grid"]["threshold"],
                     "best_threshold_of_the_kept_ones_on_the_scored_eyes": best_thr, "S_at_that_threshold": s_best, "lost_to_the_threshold_rule": s_best - s_rule,
                     "loss_last": rec["loss_last"], "loss_not_finite": rec.get("loss_not_finite"), "steps": rec["steps"], "lr": rec["lr"],
                     "labelled_share_of_the_five_trained_images": sum(im["labelled"] for im in tr["images"]) / sum(im["pixels"] for im in tr["images"]),
                     "share_marked_on_the_five_trained_images": sum(im["marked"][i] for im in tr["images"]) / sum(im["pixels"] for im in tr["images"]),
                     "share_marked_on_the_validation_eyes": rec["summary"]["pred_fraction"]["mean"], "ceiling": rec["output_check"]["ceiling"],
                     "made_again": "new" if again is None else "made again: equal" if again["equal"] else "MADE AGAIN: NOT EQUAL", "wall_s": rec.get("wall_s"), "s_per_step": rec.get("s_per_step")})
    return rows


def spreads(S, rd: dict, plan: dict) -> dict:  # noqa: ANN001
    """What the two initialisations lie apart, and the two seeds of a pre-training: root mean square over the draws, per size and rate."""
    out: dict = {"initialisations": {}, "seeds_of_a_pretraining": {}}
    for net in plan["net_order"]:
        for variant in ("fast", "slow"):
            for name, a, b in [("scratch against scratch_b", "scratch", "scratch_b")] + [(f"{x}_s0 against {x}_s1", f"{x}_s0", f"{x}_s1") for x in plan["sim_sets"]]:
                d = [S(net, a, variant, k) - S(net, b, variant, k) for k in plan["draws"] if S(net, a, variant, k) is not None and S(net, b, variant, k) is not None]
                if d:
                    out["initialisations" if a == "scratch" else "seeds_of_a_pretraining"][f"{net}, {variant}, {name}"] = {"draws": len(d), "root_mean_square": math.sqrt(mean([x * x for x in d])),
                                                                                                                         "mean": mean(d)}
    return out


def build(plan: dict, sha: str) -> dict:
    R = Records(plan, sha)
    rd = plan["reading"]
    eyes = plan["scored_ids"][TEST]
    small, wider = rd["small"], rd["wider"]
    S = R.getter("rule")
    cells = cell_rows(R, plan)
    doc = {"experiment": "E35", "table_maker": str(Path(__file__).resolve()), "table_maker_sha256": fd_plan.sha256_of(Path(__file__).resolve()), "counts_module_sha256": fd_plan.sha256_of(fd_paths.HERE / "lg_counts.py"),
           "addendum_sha256": sha, "made_utc": utc(), "every_sentence_carries": rd["every_sentence"],
           "records": {"all": len(R.recs), "cells": len(cells), "cells_of_the_plan": len(fd_plan.cells(plan)), "every_S_is_its_records_mean": all(r["S_is_the_records_mean"] for r in cells),
                       "cells_made_again_that_are_not_equal": [f"{r['net']} {r['variant']} d{r['draw']} {r['init']}" for r in cells if r["made_again"] == "MADE AGAIN: NOT EQUAL"],
                       "cells_with_a_ceiling": [f"{r['net']} {r['variant']} d{r['draw']} {r['init']}" for r in cells if r["ceiling"]],
                       "cells_with_a_loss_that_is_not_finite": [f"{r['net']} {r['variant']} d{r['draw']} {r['init']}" for r in cells if r["loss_not_finite"]]},
           "note_on_the_draws": "four eyes stand in two of the six draws of the labelled images (26 different of 30): the draws are not quite independent",
           "R6": {n: with_marks(lambda g, n=n: r6(g, rd, n), R, eyes) for n in (small, wider)},
           "R1": {n: with_marks(lambda g, n=n: r1(g, rd, n), R, eyes) for n in (small, wider)},
           "R2": with_marks(lambda g: r2(g, rd), R, eyes),
           "R3": {f"{kind}, {n}, {v}, draws {dr[0]} to {dr[-1]}": with_marks(lambda g, kind=kind, n=n, v=v, dr=dr: r3(g, rd, kind, n, v, dr), R, eyes)
                  for kind in ("project", "curves") for n in (small, wider) for v in ("fast", "slow") for dr in ([rd["q2_draws"]] + ([rd["q1_draws"]] if (kind, v) == ("project", "fast") else []))},
           "R4": {}, "R5": r5(R, rd), "spreads": spreads(S, rd, plan), "cells": cells}
    for n in (small, wider):
        per = {v: with_marks(lambda g, n=n, v=v: r4(g, rd, n, v), R, eyes) for v in ("fast", "slow")}
        doc["R4"][n] = {"fast": per["fast"], "slow": per["slow"], "after_five_labels": r4_size(per["fast"], per["slow"])}
    doc["R4"]["wider_minus_small"] = {v: with_marks(lambda g, v=v: r4_sizes(g, rd, v), R, eyes) for v in ("fast", "slow")}
    return doc


def f4(x) -> str:  # noqa: ANN001
    return "-" if x is None else f"{x:+.4f}"


def word_line(title: str, r: dict, what: str = "mean") -> str:
    if r.get("word") is None and "mean" not in r and "D" not in r:
        return f"- {title}: **{r.get('why', 'no word')}**" + (f" (whole draws: {r.get('draws')})" if "draws" in r else "")
    num = r.get(what, r.get("D", r.get("E")))
    half = r.get("half_width", r.get("h_K"))
    bits = [f"**{r['word']}**", f"{f4(num)}"]
    if half is not None:
        bits.append(f"half width {half:.4f}" + (f" ({f4(r['low'])} to {f4(r['high'])})" if "low" in r else ""))
    if "draws" in r:
        bits.append(f"draws {r['draws']}")
    if r.get("sentence"):
        bits.append(r["sentence"])
    if r.get("resolves") is not None:
        bits.append(f"resolves {r['resolves']:.4f}")
    if r.get("carries"):
        bits.append(r["carries"])
    if r.get("marks"):
        bits.append("marks: " + ", ".join(r["marks"]))
    return f"- {title}: " + "; ".join(bits)


def markdown(doc: dict, plan: dict) -> str:
    rd = plan["reading"]
    small, wider = rd["small"], rd["wider"]
    lines = ["# E35, a wider network in the few-label test: tables", "",
             f"Written {doc['made_utc']} UTC by `code/lg_tables.py` (SHA-256 `{doc['table_maker_sha256']}`) from the records of `runs/` under the addendum `{doc['addendum_sha256']}`. "
             f"{doc['records']['cells']} of {doc['records']['cells_of_the_plan']} cells have a record. Every word below is printed by the code from the rule of the addendum (section 4); "
             f"a mark stands beside a word and decides nothing. Every sentence carries: {doc['every_sentence_carries']}. {doc['note_on_the_draws']}. A point is 0.01 of Dice.", "",
             f"Cells made again that are not the earlier record: {doc['records']['cells_made_again_that_are_not_equal'] or 'none'}. Cells with a ceiling: {doc['records']['cells_with_a_ceiling'] or 'none'}. "
             f"Cells with a loss that is not finite: {doc['records']['cells_with_a_loss_that_is_not_finite'] or 'none'}. Every S is its record's own mean: {doc['records']['every_S_is_its_records_mean']}.", "",
             "## R6. Is training from scratch trained out at 0.002?", ""]
    for n in (small, wider):
        lines.append(word_line(f"`{n}`: E, what twice the steps give", doc["R6"][n], "E") + f"; {FOUR_TIMES}")
    lines += ["", "## R1. The gain at one size, at 0.002 (the four starts of this project's kind against the same from-scratch runs: ONE finding)", ""]
    for n in (small, wider):
        r = doc["R1"][n]
        lines.append(word_line(f"`{n}`: G", r))
        if "values" in r:
            cur = r["the_curves_gain_against_the_same_from_scratch_runs_printed_and_no_second_finding"]
            lines.append(f"  - per draw {[round(x, 4) for x in r['values']]}; against scratch with twice the steps (draws {r['G2_draws']}): {f4(r['G2_against_scratch_with_twice_the_steps'])}; "
                         f"the curves' gain against the same runs (printed, no second finding): {f4(cur['mean'])}")
    lines += ["", "## R2. Q1: the gain of the wider network minus the gain of the small one", ""]
    r = doc["R2"]
    lines.append(word_line("DD", r))
    if "values" in r:
        b = r["printed_beside_and_deciding_nothing"]
        lines.append(f"  - per draw {[round(x, 4) for x in r['values']]}; E(wider) - E(small) {f4(r['E_wider_minus_E_small'])}" + (f"; a change of a point or more is excluded: {r['a_change_of_a_point_or_more_is_excluded']}" if "sentence" in r else ""))
        for k, v in b.items():
            if isinstance(v, dict) and "interval" in v:
                iv = v["interval"]
                lines.append(f"  - {k}: {f4(iv['mean']) if iv else '-'}" + (f", half width {iv['half_width']:.4f}" if iv else "") + f"; {v['sentence']}")
            elif isinstance(v, dict) and "mean" in v:
                lines.append(f"  - {k}: {f4(v['mean'])}, half width {v['half_width']:.4f}")
            elif isinstance(v, dict):
                lines.append(f"  - {k}: " + ", ".join(f"{a} {f4(x)}" for a, x in v.items()))
            else:
                lines.append(f"  - {k}: not read")
    lines += ["", "## R3. Two draws of one set after labels (the second draw's two trainings minus the first draw's two)", ""]
    for k, r in doc["R3"].items():
        lines.append(word_line(k, r) + (f"; seed by seed {[round(x, 4) for x in r['seed_by_seed']]}" if "seed_by_seed" in r else ""))
    lines += ["", f"## R4. Q2: this project's pictures against random curves ({KINDS_SENTENCE})", ""]
    for n in (small, wider):
        for v in ("fast", "slow"):
            r = doc["R4"][n][v]
            lines.append(word_line(f"`{n}`, {v}: D", r, "D"))
            if "across" in r:
                lines.append(f"  - set means {{{', '.join(f'{a} {x:.4f}' for a, x in r['set_means'].items())}}}; inside a kind: w_P {f4(r['w_P'])}, w_C {f4(r['w_C'])}; across: "
                             + ", ".join(f"{a} {f4(x)}" for a, x in r["across"].items()) + f"; seed 0 alone {f4(r['D_with_seed_0_alone'])}, seed 1 alone {f4(r['D_with_seed_1_alone'])}; conditions "
                             + ", ".join(f"({k.split(' ')[0]}) {'holds' if ok else 'fails'}" for k, ok in r["conditions"].items()))
        a = doc["R4"][n]["after_five_labels"]
        lines.append(f"- `{n}`, after five labels: **{a.get('word') or a.get('why')}**" + (f" (D {f4(a['D_at_0.002'])} at 0.002, {f4(a['D_at_0.0003'])} at 0.0003)" if a.get("word") else ""))
    for v in ("fast", "slow"):
        lines.append(word_line(f"D(wider) - D(small), {v}", doc["R4"]["wider_minus_small"][v]))
    lines += ["", f"## R5. No label ({NO_LABEL_SENTENCE})", ""]
    for n in (small, wider):
        r = doc["R5"].get(n, {})
        if r.get("word") is None:
            lines.append(f"- `{n}`: **{r.get('why', 'not read')}**")
            continue
        g = r["lowest_of_this_projects_four_minus_highest_of_the_curves_four"]
        lines.append(f"- `{n}`: **{r['word']}**; lowest of this project's four minus highest of the curves' four: {f4(g['own_threshold'])} at their own thresholds, "
                     f"{f4(g['threshold_from_the_140_training_eyes'])} at the threshold from the 140 training eyes; own threshold: "
                     + ", ".join(f"{a} {x:.4f}" for a, x in r["own_threshold"].items()) + "; from the training eyes: " + ", ".join(f"{a} {x:.4f}" for a, x in r["threshold_from_the_140_training_eyes"].items()))
    if "wider_minus_small" in doc["R5"]:
        w = doc["R5"]["wider_minus_small"]
        lines.append(f"- wider minus small, this project's four starts: **{w['word']}**; {f4(w['own_threshold']['mean'])} (half width {w['own_threshold']['half_width']:.4f}) at their own thresholds, "
                     f"{f4(w['threshold_from_the_140_training_eyes']['mean'])} (half width {w['threshold_from_the_140_training_eyes']['half_width']:.4f}) at the threshold from the training eyes")
    lines += ["", "## What two initialisations, and two seeds of a pre-training, lie apart (root mean square over the draws)", ""]
    for grp, rows in doc["spreads"].items():
        for k, v in rows.items():
            lines.append(f"- {k}: {v['root_mean_square']:.4f} over {v['draws']} draws (mean {f4(v['mean'])})")
    lines += ["", "## Every cell", "", "| network | variant | start | draw | S | threshold | S, wider grid | best threshold | lost to the rule | end loss | labelled share (5) | marked share (5) | marked share (val) | ceiling | made again |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in doc["cells"]:
        lines.append(f"| {c['net']} | {c['variant']} | {c['init']} | {c['draw']} | {c['S']:.4f} | {c['threshold']} | {c['S_on_the_wider_grid']:.4f} | {c['best_threshold_of_the_kept_ones_on_the_scored_eyes']} | "
                     f"{c['lost_to_the_threshold_rule']:.4f} | {c['loss_last']:.3f}{' NOT FINITE' if c['loss_not_finite'] else ''} | {c['labelled_share_of_the_five_trained_images']:.4f} | "
                     f"{c['share_marked_on_the_five_trained_images']:.4f} | {c['share_marked_on_the_validation_eyes']:.4f} | {'CEILING' if c['ceiling'] else 'no'} | {c['made_again']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    try:
        plan, sha = fd_plan.load()
        doc = build(plan, sha)
    except (FileNotFoundError, ValueError) as exc:
        print(f"NOT WRITTEN: {exc}")
        return 2
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    fd_paths.RESULTS_MD.write_text(markdown(doc, plan))
    print(f"{utc()} tables written by lg_tables.py {doc['table_maker_sha256'][:12]}: {doc['records']['cells']} of {doc['records']['cells_of_the_plan']} cells; Q1: {doc['R2'].get('word') or doc['R2'].get('why')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
