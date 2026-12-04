"""Every table of the third few-label experiment again, from the records, by the checker's own code. No PyTorch.

    python -I -B v_tables.py   -> out/tables_mine.json, out/tables_compare.json, out/tables.txt

Nothing of the colleague's table maker (fe_tables.py), of the first test's rule functions (fd_tables.py) or of the two
second computations (fe_check.py, fe_second.py) is imported. The rule of a cell, the marks, the reading of a set from
its two trainings, the statement over two rates, the pairs of sets, 'carried', the column 'chosen on the k images',
the rate effect and the two parts of the first test's unequal difference are written here from the addendum's text
(sections 4.1 to 4.10). Scores are means of the per-image rows of a record, never its summary.

Then the colleague's results.json is walked, leaf by leaf, and every leaf that I compute is held against mine.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

RATES = ("fast", "slow")
lines: list[str] = []


def say(s: str = "") -> None:
    lines.append(s)
    print(s)


# ------------------------------------------------------------------------------------------------------------ records

E3 = vc.load_runs(vc.RUNS)
E1 = vc.load_runs(vc.FIRST / "runs")
E2 = vc.load_runs(vc.SECOND / "runs")


def rec3(variant: str, test: str, k: int, d: int, init: str) -> dict | None:
    return E3.get(f"fewequal__{variant}__{test}__unet__k{k}__d{d}__{init}")


def rec1(test: str, k: int, d: int, init: str) -> dict | None:
    return E1.get(f"fewdev__{test}__unet__k{k}__d{d}__{init}")


def rec2(variant: str, test: str, k: int, d: int, init: str) -> dict | None:
    return E2.get(f"fewrate__{variant}__{test}__unet__k{k}__d{d}__{init}")


def view(r: dict) -> dict:
    rows = [x["dice"] for x in r["per_image"]]
    wrows = [x["dice"] for x in r["wider_grid"]["per_image"]]
    return {"score": vc.mean(rows), "wide": vc.mean(wrows), "rows": rows, "wrows": wrows, "thr": r["threshold"], "thr_wide": r["wider_grid"]["threshold"],
            "fit": r["select_score"], "fit_wide": r["wider_grid"]["select_score"], "end_loss": r["loss_last"], "marked": vc.mean([x["pred_fraction"] for x in r["per_image"]]),
            "end_of_grid": r["threshold"] in (vc.GRID[0], vc.GRID[-1]), "ceiling": bool(r["output_check"]["ceiling"]), "nothing_marked": r["output_check"]["pictures_with_nothing_marked"],
            "highest_output": r["output_check"]["highest_output"]}


def arm_of(views: list[dict]) -> dict:
    n = len(views)
    if n == 0:
        return {"n": 0}
    out = {"n": n, "per_draw": [v["score"] for v in views], "mean": vc.mean([v["score"] for v in views]), "mean_wide": vc.mean([v["wide"] for v in views]),
           "thresholds": [v["thr"] for v in views], "thresholds_wide": [v["thr_wide"] for v in views], "fit": vc.mean([v["fit"] for v in views]),
           "end_loss": vc.mean([v["end_loss"] for v in views]), "marked": vc.mean([v["marked"] for v in views]), "threshold_at_end_of_grid": sum(v["end_of_grid"] for v in views),
           "ceilings": sum(v["ceiling"] for v in views), "pictures_with_nothing_marked": sum(v["nothing_marked"] for v in views)}
    out["sd"] = vc.sd(out["per_draw"]) if n > 1 else None
    return out


def cell(a: list[dict], b: list[dict]) -> dict:
    """The paired difference a minus b over the draws, read by the rule (a and b: views in draw order)."""
    n = min(len(a), len(b))
    if n < 3:
        return {"n": n, "reading": "incomplete", "mark": ""}
    ds = [x["score"] - y["score"] for x, y in zip(a, b)]
    dw = [x["wide"] - y["wide"] for x, y in zip(a, b)]
    reading = vc.read_cell(ds, dw)
    loo = vc.without_one_image([x["rows"] for x in a], [y["rows"] for y in b])
    m = vc.mean(ds)
    sign = 1.0 if m > 0 else -1.0
    n_sign = sum(1 for x, y in zip(a, b) for p, q in zip(x["rows"], y["rows"]) if sign * (p - q) > 0)
    return {"n": n, "per_draw": ds, "per_draw_wide": dw, "mean": m, "sd": vc.sd(ds), "mean_wide": vc.mean(dw), "sd_wide": vc.sd(dw), "reading": reading,
            "harness_grid_alone": vc.one_grid(ds), "wider_grid_alone": vc.one_grid(dw), "why": vc.why_nothing(ds) if vc.one_grid(ds) == "nothing" else ("wider grid" if reading == "nothing" else ""),
            "mark": vc.mark_of(reading, ds, loo), "without_one_image": [min(loo), max(loo)], "image_draws_with_the_sign_of_the_mean": [n_sign, sum(len(x["rows"]) for x in a)],
            "fit": vc.mean([x["fit"] - y["fit"] for x, y in zip(a, b)]), "loss": vc.mean([x["end_loss"] - y["end_loss"] for x, y in zip(a, b)]),
            "without_one_draw": [vc.mean([ds[i] for i in range(3) if i != j]) for j in range(3)]}


def combine(readings: list[str]) -> str:
    """4.3 (two trainings of a set) and 4.5 (the pairings of two sets): one reading if all agree, otherwise 'differ'."""
    if any(r == "incomplete" for r in readings):
        return "incomplete"
    return readings[0] if len(set(readings)) == 1 else "differ"


def statement(fast: str, slow: str, pair: bool = False) -> str:
    if "incomplete" in (fast, slow):
        return "incomplete"
    if "differ" in (fast, slow):
        return "it depends on the training"
    if fast == slow == "up":
        return "a better start" if pair else "helps"
    if fast == slow == "down":
        return "a worse start" if pair else "costs"
    if fast == slow == "nothing":
        return "no difference shown"
    return "it depends on the rate"


def carried(readings: list[str]) -> str:
    ups, downs = readings.count("up"), readings.count("down")
    if ups >= 2 and downs == 0:
        return "carried, up"
    if downs >= 2 and ups == 0:
        return "carried, down"
    if ups and downs:
        return "no: the direction changes with k"
    if ups or downs:
        return "at one k only"
    return "nothing"


def to_direction(s: str) -> str:
    return "up" if s in ("helps", "a better start") else "down" if s in ("costs", "a worse start") else "nothing"


def chosen_views(fast: list[dict], slow: list[dict]) -> list[dict]:
    """4.8: per draw the rate whose run scores higher on its own k training images; on an exact tie 0.0003. The wider
    grid chooses by the wider grid's score on the k images and is read on the wider grid."""
    out = []
    for f, s in zip(fast, slow):
        h = f if f["fit"] > s["fit"] else s
        w = f if f["fit_wide"] > s["fit_wide"] else s
        out.append({**h, "wide": w["wide"], "wrows": w["wrows"], "chose_fast": h is f, "chose_fast_wide": w is f})
    return out


# -------------------------------------------------------------------------------------------------------------- build

def build() -> dict:
    doc: dict = {"tests": {}}
    for test in vc.TESTS:
        starts = list(vc.STARTS[test])
        inits = ["scratch"] + starts
        tdoc: dict = {"zero": {}, "k": {}, "over_k": {"sets": {}, "pairs": {}}, "group_d": {}}
        for s in starts:
            z = E3.get(f"fewequal__zero__{test}__unet__{s}")
            if z:
                rows = [x["dice"] for x in z["per_image"]]
                tdoc["zero"][s] = {"score": vc.mean(rows), "threshold": z["threshold"], "rows": rows, "marked": vc.mean([x["pred_fraction"] for x in z["per_image"]]),
                                   "ceiling": bool(z["output_check"]["ceiling"])}
        ks_run = [k for k in vc.KS if any(rec3(v, test, k, d, i) for v in RATES for d in vc.DRAWS for i in inits)]
        for k in ks_run:
            V = {i: {v: [view(r) for d in vc.DRAWS if (r := rec3(v, test, k, d, i))] for v in RATES} for i in inits}
            kd: dict = {"arms": {i: {v: arm_of(V[i][v]) for v in RATES if V[i][v]} for i in inits if any(V[i][v] for v in RATES)}, "vs_scratch": {}, "sets": {}, "pairs": [],
                        "rate_effect": {}, "parts": {}, "chosen_counts": {}}
            CH = {i: chosen_views(V[i]["fast"], V[i]["slow"]) if len(V[i]["fast"]) == 3 == len(V[i]["slow"]) else [] for i in inits}
            for i in inits:
                if len(V[i]["fast"]) == 3 == len(V[i]["slow"]):
                    kd["rate_effect"][i] = cell(V[i]["fast"], V[i]["slow"])
                    higher_fast = [f["score"] > s["score"] for f, s in zip(V[i]["fast"], V[i]["slow"])]
                    kd["chosen_counts"][i] = {"draws": 3, "chose_0.002": sum(c["chose_fast"] for c in CH[i]), "chose_0.002_wide": sum(c["chose_fast_wide"] for c in CH[i]),
                                              "chosen_rate_is_the_higher_on_validation": sum(c["chose_fast"] == h for c, h in zip(CH[i], higher_fast)),
                                              "higher_on_validation_is_0.002": sum(higher_fast)}
            for i in starts:
                row = {v: cell(V[i][v], V["scratch"][v]) for v in RATES}
                row["chosen"] = cell(CH[i], CH["scratch"]) if CH[i] and CH["scratch"] else {"n": 0, "reading": "incomplete", "mark": ""}
                if vc.STARTS[test][i][2] == 1 and i != "kreitnerstroke":
                    row["first_test_unequal"] = cell(V[i]["slow"], V["scratch"]["fast"])
                    if row["first_test_unequal"]["n"] == 3 and row["slow"]["n"] == 3:
                        rate_part = cell(V["scratch"]["slow"], V["scratch"]["fast"])
                        exact = all(abs(u - (a + b)) < 1e-12 for u, a, b in zip(row["first_test_unequal"]["per_draw"], row["slow"]["per_draw"], rate_part["per_draw"]))
                        kd["parts"][i] = {"unequal": row["first_test_unequal"]["mean"], "start_minus_scratch_both_slow": row["slow"]["mean"],
                                          "scratch_slow_minus_scratch_fast": rate_part["mean"], "per_draw_sum_is_exact": exact}
                kd["vs_scratch"][i] = row
            for sname, members in vc.SETS[test].items():
                srow: dict = {"trainings": members, "one_training": len(members) == 1}
                for r in ("fast", "slow", "chosen"):
                    cells = [kd["vs_scratch"][m][r] for m in members]
                    srow[r] = combine([c["reading"] for c in cells])
                    srow[r + "_marks"] = sorted({c["mark"] for c in cells if c.get("mark")})
                    srow[r + "_means"] = [c.get("mean") for c in cells]
                srow["statement"] = statement(srow["fast"], srow["slow"])
                if len(members) == 2:
                    srow["apart"] = {v: cell(V[members[0]][v], V[members[1]][v]) for v in RATES}
                    if all(m in tdoc["zero"] for m in members):
                        srow["apart_before_any_label"] = tdoc["zero"][members[0]]["score"] - tdoc["zero"][members[1]]["score"]
                if srow["statement"] == "helps":
                    means = [m for r in RATES for m in srow[r + "_means"]]
                    srow["labels_or_time"] = "better use of labels" if (k == 20 or min(means) > vc.WELL_ABOVE) else "no more than a saving of training time"
                kd["sets"][sname] = srow
            for a_set, b_set in vc.PAIRS[test]:
                prow: dict = {"a": a_set, "b": b_set, "pairings": {}}
                for v in RATES:
                    cells = []
                    for am in vc.SETS[test][a_set]:
                        for bm in vc.SETS[test][b_set]:
                            c = cell(V[am][v], V[bm][v])
                            cells.append({"a": am, "b": bm, **c})
                    prow["pairings"][v] = cells
                    prow[v] = combine([c["reading"] for c in cells])
                    prow[v + "_marks"] = sorted({c["mark"] for c in cells if c.get("mark")})
                prow["statement"] = statement(prow["fast"], prow["slow"], pair=True)
                kd["pairs"].append(prow)
            tdoc["k"][str(k)] = kd
        # over k (4.6): on the statements, and per rate on the readings
        for sname in vc.SETS[test]:
            st = {k: tdoc["k"][k]["sets"][sname]["statement"] for k in tdoc["k"]}
            whole = len(st) == 3 and all(s != "incomplete" for s in st.values())
            tdoc["over_k"]["sets"][sname] = {"statements": st, "carried": carried([to_direction(s) for s in st.values()]) if whole else "incomplete"}
            for v, name in (("fast", "carried_at_0.002"), ("slow", "carried_at_0.0003")):
                rd = [tdoc["k"][k]["sets"][sname][v] for k in tdoc["k"]]
                tdoc["over_k"]["sets"][sname][name] = carried([r if r in ("up", "down") else "nothing" for r in rd]) if whole else "incomplete"
        for n, (a_set, b_set) in enumerate(vc.PAIRS[test]):
            st = {k: tdoc["k"][k]["pairs"][n]["statement"] for k in tdoc["k"]}
            whole = len(st) == 3 and all(s != "incomplete" for s in st.values())
            row = {"statements": st, "carried": carried([to_direction(s) for s in st.values()]) if whole else "incomplete"}
            for v, name in (("fast", "carried_at_0.002"), ("slow", "carried_at_0.0003")):
                rd = [tdoc["k"][k]["pairs"][n][v] for k in tdoc["k"]]
                row[name] = carried([r if r in ("up", "down") else "nothing" for r in rd]) if whole else "incomplete"
            tdoc["over_k"]["pairs"][f"{a_set} minus {b_set}"] = row
        # group d: the three experiments side by side on ROSE-1 superficial and Giarratano (4.11); a difference between records of two experiments is a dagger description
        if test in ("rose1_svc", "giarratano"):
            for k in vc.KS:
                def src(rate: str, init: str) -> tuple[list[dict], str]:
                    own = [view(r) for d in vc.DRAWS if (r := rec3(rate, test, k, d, init))]
                    if len(own) == 3:
                        return own, "E3"
                    if rate == "fast":
                        var = "base" if init == "scratch" else "rate"
                        got = [view(r) for d in vc.DRAWS if (r := rec2(var, test, k, d, init))]
                        return (got, "E2") if len(got) == 3 else ([], "")
                    if init == "scratch":
                        got = [view(r) for d in vc.DRAWS if (r := rec2("slow", test, k, d, init))]
                        return (got, "E2") if len(got) == 3 else ([], "")
                    got = [view(r) for d in vc.DRAWS if (r := rec1(test, k, d, init))]
                    return (got, "E1") if len(got) == 3 else ([], "")

                G = {i: {v: src(v, i) for v in RATES} for i in inits}
                g: dict = {"arms": {}, "vs_scratch": {}, "rate_effect": {}}
                for i in inits:
                    g["arms"][i] = {v: {"mean": vc.mean([x["score"] for x in G[i][v][0]]), "per_draw": [x["score"] for x in G[i][v][0]], "source": G[i][v][1],
                                        "fit": vc.mean([x["fit"] for x in G[i][v][0]]), "end_loss": vc.mean([x["end_loss"] for x in G[i][v][0]])} for v in RATES if G[i][v][0]}
                    if G[i]["fast"][0] and G[i]["slow"][0]:
                        g["rate_effect"][i] = {**cell(G[i]["fast"][0], G[i]["slow"][0]), "sources": sorted({G[i]["fast"][1], G[i]["slow"][1]})}
                first_scratch = [view(r) for d in vc.DRAWS if (r := rec1(test, k, d, "scratch"))]
                for i in starts:
                    row = {}
                    for v in RATES:
                        if G[i][v][0] and G["scratch"][v][0]:
                            row[v] = {**cell(G[i][v][0], G["scratch"][v][0]), "sources": sorted({G[i][v][1], G["scratch"][v][1]})}
                    first_start = [view(r) for d in vc.DRAWS if (r := rec1(test, k, d, i))]
                    if len(first_start) == 3 == len(first_scratch):
                        row["first_test_unequal"] = cell(first_start, first_scratch)
                    g["vs_scratch"][i] = row
                tdoc["group_d"][str(k)] = g
        doc["tests"][test] = tdoc
    return doc


# ------------------------------------------------------------------------------------------------------------ compare

NUM_KEYS = {"mean", "sd", "mean_wide", "sd_wide", "fit", "loss", "end_loss", "marked", "score", "apart_before_any_label", "unequal", "start_minus_scratch_both_slow",
            "scratch_slow_minus_scratch_fast"}
LIST_KEYS = {"per_draw", "per_draw_wide", "without_one_image", "thresholds", "thresholds_wide", "rows", "image_draws_with_the_sign_of_the_mean"}
WORD_KEYS = {"reading", "mark", "statement", "carried", "carried_at_0.002", "carried_at_0.0003", "fast", "slow", "chosen"}
INT_KEYS = {"n", "threshold_at_end_of_grid", "ceilings", "pictures_with_nothing_marked", "draws", "chose_0.002", "chosen_rate_is_the_higher_on_validation", "higher_on_validation_is_0.002",
            "threshold", "ceiling", "per_draw_sum_is_exact", "one_training"}


def norm_word(key: str, v):  # noqa: ANN001, ANN201
    if isinstance(v, str):
        s = v
        for a, b in (("a better start than b", "a better start"), ("a worse start than b", "a worse start")):
            s = s.replace(a, b)
        if s.startswith("a better start"):
            return "a better start"
        if s.startswith("a worse start"):
            return "a worse start"
        if s == "the two trainings differ" or s == "the trainings differ":
            return "differ"
        return s
    return v


def compare(theirs, mine, path: str, stats: Counter, bad: list, skipped: Counter) -> None:  # noqa: ANN001
    if isinstance(theirs, dict):
        if not isinstance(mine, dict):
            skipped[path.rsplit("/", 1)[-1] + " (branch not computed)"] += 1
            return
        for key, tv in theirs.items():
            p = f"{path}/{key}"
            if key not in mine:
                if isinstance(tv, (dict, list)) and key not in LIST_KEYS:
                    skipped[key + " (branch not computed)"] += 1
                else:
                    skipped[key] += 1
                continue
            mv = mine[key]
            if isinstance(tv, dict):
                compare(tv, mv, p, stats, bad, skipped)
            elif key in ("source", "sources"):
                stats["sources (which experiment a number is of)"] += 1
                if sorted(tv) != sorted([mv] if isinstance(mv, str) else mv):
                    bad.append((p, tv, mv))
            elif isinstance(tv, list) and key not in LIST_KEYS and key not in ("fast_marks", "slow_marks", "chosen_marks", "fast_means", "slow_means", "chosen_means", "trainings"):
                if isinstance(mv, list) and len(mv) == len(tv):
                    for n, (x, y) in enumerate(zip(tv, mv)):
                        compare(x, y, f"{p}[{n}]", stats, bad, skipped)
                else:
                    bad.append((p, "lists of different length"))
            elif key in ("fast_marks", "slow_marks", "chosen_marks"):
                stats["marks of a set or pair"] += 1
                if sorted(tv) != sorted(mv):
                    bad.append((p, tv, mv))
            elif key in ("fast_means", "slow_means", "chosen_means"):
                for x, y in zip(tv, mv):
                    if x is None or y is None:
                        continue
                    stats["numbers"] += 1
                    if abs(x - y) > 1e-9:
                        bad.append((p, x, y))
            elif key == "trainings":
                stats["words"] += 1
                if tv != mv:
                    bad.append((p, tv, mv))
            elif key in LIST_KEYS:
                if tv is None or mv is None or len(tv) != len(mv):
                    if not (tv in (None, []) and mv in (None, [])):
                        bad.append((p, "list missing or of another length", tv, mv))
                    continue
                for x, y in zip(tv, mv):
                    stats["ranges without one image" if key == "without_one_image" else "numbers"] += 1
                    if abs(x - y) > 1e-9:
                        bad.append((p, x, y))
            elif key in NUM_KEYS:
                if tv is None and mv is None:
                    continue
                stats["numbers"] += 1
                if tv is None or mv is None or abs(tv - mv) > 1e-9:
                    bad.append((p, tv, mv))
            elif key in WORD_KEYS:
                kind = {"reading": "readings of a cell", "mark": "marks of a cell", "statement": "statements", "carried": "carried", "carried_at_0.002": "carried",
                        "carried_at_0.0003": "carried"}.get(key, "readings of a set or pair at a rate")
                stats[kind] += 1
                if norm_word(key, tv) != norm_word(key, mv):
                    bad.append((p, tv, mv))
            elif key in INT_KEYS:
                stats["counts"] += 1
                if tv != mv:
                    bad.append((p, tv, mv))
            else:
                skipped[key] += 1
    else:
        skipped["(leaf) " + path.rsplit("/", 1)[-1]] += 1


def main() -> int:
    mine = build()
    (vc.OUT / "tables_mine.json").write_text(json.dumps(mine, indent=1))
    theirs = json.loads((vc.BUILD / "results.json").read_text())
    stats: Counter = Counter()
    bad: list = []
    skipped: Counter = Counter()
    for test in vc.TESTS:
        t, m = theirs["tests"][test], mine["tests"][test]
        compare(t["zero"], m["zero"], f"{test}/zero", stats, bad, skipped)
        compare(t["k"], m["k"], f"{test}/k", stats, bad, skipped)
        compare(t["over_k"], m["over_k"], f"{test}/over_k", stats, bad, skipped)
        compare(t["group_d"], m["group_d"], f"{test}/group_d", stats, bad, skipped)
    say(f"# The tables again, {vc.utc()} UTC")
    say(f"the colleague's results.json: written {theirs['written_utc']}, {theirs['n_trainings']} trainings, {theirs['n_readings']} readings, problems {theirs['problems']}, "
        f"versions of the code {theirs['versions_of_the_code']}")
    say(f"leaves of results.json held against my own computation: {dict(stats)}; total {sum(stats.values())}")
    say(f"that differ: {len(bad)}")
    for b in bad[:40]:
        say("  DIFFERS " + json.dumps(b))
    say(f"leaves of results.json that I did not compute again (by key): {dict(skipped)}")
    (vc.OUT / "tables_compare.json").write_text(json.dumps({"written_utc": vc.utc(), "compared": dict(stats), "total": sum(stats.values()), "differ": bad, "not_computed_again": dict(skipped)}, indent=1))

    # ---- a short print of what the rule gives, for the log
    for test in vc.TESTS:
        m = mine["tests"][test]
        say(f"\n## {test}")
        say("before any label: " + ", ".join(f"{s} {z['score']:.4f} (thr {z['threshold']})" for s, z in m["zero"].items()))
        for k, kd in m["k"].items():
            say(f"### k = {k}")
            for i, a in kd["arms"].items():
                say(f"  arm {i:26s} " + "  ".join(f"{v}: {a[v]['mean']:.4f} thr {a[v]['thresholds']} fit {a[v]['fit']:.4f} loss {a[v]['end_loss']:.3f} marked {a[v]['marked']:.4f} ceil {a[v]['ceilings']}" for v in RATES if v in a))
            for i, row in kd["vs_scratch"].items():
                parts = []
                for v in ("fast", "slow", "chosen", "first_test_unequal"):
                    c = row.get(v)
                    if c and c["n"] == 3:
                        parts.append(f"{v}: {c['mean']:+.4f}±{c['sd']:.4f} [{c['without_one_image'][0]:+.4f},{c['without_one_image'][1]:+.4f}] {c['reading']}{(' ' + c['mark']) if c['mark'] else ''}")
                say(f"  {i:26s} " + " | ".join(parts))
            for sname, s in kd["sets"].items():
                say(f"  SET {sname:22s} fast {s['fast']}{s['fast_marks']} slow {s['slow']}{s['slow_marks']} chosen {s['chosen']} -> {s['statement']}"
                    + (f"; {s['labels_or_time']}" if "labels_or_time" in s else "")
                    + (f"; apart fast {s['apart']['fast']['mean']:+.4f} slow {s['apart']['slow']['mean']:+.4f} before {s.get('apart_before_any_label', float('nan')):+.4f}" if "apart" in s and s["apart"]["fast"]["n"] == 3 else ""))
            for p in kd["pairs"]:
                def rng(v: str) -> str:
                    ms = [c["mean"] for c in p["pairings"][v] if c["n"] == 3]
                    rd = Counter(c["reading"] for c in p["pairings"][v])
                    return f"{min(ms):+.4f}..{max(ms):+.4f} {dict(rd)}" if ms else "incomplete"
                say(f"  PAIR {p['a']} minus {p['b']}: fast {rng('fast')} -> {p['fast']}{p['fast_marks']}; slow {rng('slow')} -> {p['slow']}{p['slow_marks']}; {p['statement']}")
            for i, c in kd["rate_effect"].items():
                say(f"  RATE {i:26s} 0.002 minus 0.0003: {c['mean']:+.4f}±{c['sd']:.4f} [{c['without_one_image'][0]:+.4f},{c['without_one_image'][1]:+.4f}] {c['reading']}{(' ' + c['mark']) if c['mark'] else ''}")
            say("  chosen: " + json.dumps({i: [c["chose_0.002"], c["chosen_rate_is_the_higher_on_validation"]] for i, c in kd["chosen_counts"].items()}))
        say("  over k, sets: " + json.dumps(m["over_k"]["sets"]))
        say("  over k, pairs: " + json.dumps({k: [v["carried"], v["carried_at_0.002"], v["carried_at_0.0003"]] for k, v in m["over_k"]["pairs"].items()}))
    (vc.OUT / "tables.txt").write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
