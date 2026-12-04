"""Task 1: every table of results.md made again from the run records and from my own readings of the weights.

    eval/venv/bin/python -I v1_tables.py        -> out/v1_tables.json

The report is parsed from its markdown: each table, each row, each cell taken apart into its numbers. My side gives, for
the same cell, the numbers that belong there, computed by model.py from the records (eval/runs_dev) and from out/v4
(v4_rescore.py). Nothing of the colleague's results.json or out/rescore is read.

A number of the report agrees with mine
  A  at its printed precision (half a unit of its last digit);
  B  within 1.5 units of its last digit: a network read from its weights file can put a pixel at a threshold on the other
     side, and "the threshold at which it marks what the graders mark" is the nearest edge of a grid;
  T  a threshold of the columns "at the graders' fraction" / "best single threshold": within one step of that grid (0.02 in
     logits); for a best threshold also farther when my mean Dice at the report's threshold is within 0.0005 of my best
     (a flat top);
  C  otherwise: a difference.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402
import model as M  # noqa: E402

REPORT = L.T / "results.md"
NUM = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?![\w])")


def parse_tables(text: str) -> list[dict]:
    out, heading, cur = [], "", None
    for line in text.splitlines():
        if line.startswith("#"):
            heading = line.strip("# ").strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = {"heading": heading, "header": cells, "rows": []}
                out.append(cur)
            elif set(line.replace("|", "").strip()) <= {"-"}:
                continue
            else:
                cur["rows"].append(cells)
        else:
            cur = None
    return out


def numbers(cell: str) -> list[str]:
    return NUM.findall(cell.replace("END OF GRID", "").replace("@3", "").replace("@1", ""))


def decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


class Tally:
    def __init__(self) -> None:
        self.tables: dict = {}
        self.diffs: list = []

    def cell(self, table: str, row: str, col: str, cell_text: str, mine: list, kinds: list | None = None, nets: list | None = None) -> None:
        """`mine`: the numbers that belong in the cell, in order; `kinds`: per number "v" (a value) or "t" (a threshold of a
        reading, compared in logits)."""
        t = self.tables.setdefault(table, {"cells": 0, "numbers": 0, "A": 0, "B": 0, "T": 0, "C": 0, "cells_agree": 0, "largest_deviation_units": 0.0})
        got = numbers(cell_text)
        t["cells"] += 1
        kinds = kinds or ["v"] * len(mine)
        if len(got) != len(mine):
            t["C"] += 1
            self.diffs.append({"table": table, "row": row, "col": col, "report": cell_text, "mine": [None if m is None else round(float(m), 5) for m in mine], "why": "another count of numbers"})
            return
        ok = True
        for i, (g, m, k) in enumerate(zip(got, mine, kinds)):
            t["numbers"] += 1
            d = decimals(g)
            unit = 10.0 ** (-d)
            dev = abs(abs(float(g)) - abs(m)) if k == "a" else abs(float(g) - m)  # "a": a distance printed without its sign
            if dev <= 0.5 * unit + 1e-9:
                t["A"] += 1
            elif k == "t":
                pg = min(max(float(g), 1e-9), 1 - 1e-9)
                dl = abs(L.to_logit(pg) - L.to_logit(min(max(m, 1e-9), 1 - 1e-9)))
                flat = nets is not None and i < len(nets) and nets[i] is not None and nets[i](float(g))
                # one step of the grid (0.02 in logits) and what the rounding of the printed threshold is worth in logits there, or a flat top
                if dl <= 0.021 + 0.5 * unit / (pg * (1.0 - pg)) or flat:
                    t["T"] += 1
                else:
                    t["C"] += 1
                    ok = False
                    self.diffs.append({"table": table, "row": row, "col": col, "report": g, "mine": round(float(m), 5), "why": f"threshold {dl:.3f} apart in logits"})
            elif dev <= 1.5 * unit + 1e-9:
                t["B"] += 1
                t["largest_deviation_units"] = max(t["largest_deviation_units"], dev / unit)
            else:
                t["C"] += 1
                ok = False
                self.diffs.append({"table": table, "row": row, "col": col, "report": g, "mine": round(float(m), 5), "why": f"{dev / unit:.1f} units of the last digit"})
        t["cells_agree"] += ok


def seeds_then_mean(v: list) -> list:
    return list(v) + ([float(np.mean(v))] if len(v) > 1 else [])


def key_of(first_cell: str) -> str:
    m = re.findall(r"`([^`]+)`", first_cell)
    if m:
        return m[0]
    if first_cell.startswith("best filter"):
        return "filter"
    if first_cell.startswith("NULL SET"):
        return "nullcurves"
    if first_cell.startswith("earlier simulator's pictures"):
        return "kreitnerstroke"
    if first_cell.startswith("earlier simulator"):
        return "kreitner"
    return first_cell


def flat_top(net: M.Net):
    """Is my mean Dice at this threshold within 0.0005 of my best single threshold?"""
    def f(thr: float) -> bool:
        c = net.curves()
        j = int(np.argmin(np.abs(c["fine_edges"] - L.to_logit(thr))))
        return c["fine_dice_mean"][j] >= c["fine_dice_mean"].max() - 0.0005
    return f


def pts(x: float) -> float:
    return 100.0 * x


def test_tables(tabs: list, tally: Tally, facts: dict) -> None:
    words = {"octa500_3m": "OCTA-500 3 mm", "rose1_svc": "ROSE-1 superficial", "giarratano": "Giarratano"}
    for test in M.MASK_TESTS:
        mine = [t for t in tabs if t["heading"].startswith(words[test]) and t["header"][0] == "trained on"]
        bar = [t for t in tabs if t["heading"].startswith(words[test]) and t["header"][0] == "set"]
        assert len(mine) == 1 and len(bar) == 1, (test, len(mine), len(bar))
        flt = M.filter_row(test)
        rows = {t: M.set_row(t, test) for t in M.tags_of(test)}
        facts.setdefault("rows", {})[test] = {t: {k: v for k, v in r.items()} for t, r in rows.items()}
        facts.setdefault("filter", {})[test] = {k: v for k, v in flt.items() if k != "record"}
        name = f"main table, {test}"
        seen = set()
        for cells in mine[0]["rows"]:
            k = key_of(cells[0])
            seen.add(k)
            if k == "filter":
                tally.cell(name, k, "own", cells[2], [flt["whole"], flt["val"]])
                tally.cell(name, k, "marks real", cells[4], [flt["marks_real"]])
                tally.cell(name, k, "graders", cells[5], [flt["marks_real"]])
                tally.cell(name, k, "cldice", cells[7], [flt["cldice"]])
                tally.cell(name, k, "cl rec/prec", cells[8], [flt["cl_recall"], flt["cl_precision"]])
                continue
            r = rows[k]
            ns = M.of(k, test)
            tally.cell(name, k, "seeds", cells[1], r["seeds"])
            tally.cell(name, k, "own (threshold)", cells[2], seeds_then_mean(r["own"]) + r["thresholds"])
            tally.cell(name, k, "marks own pictures (label)", cells[3], seeds_then_mean(r["marks_own"]) + [float(np.mean(r["label_own"]))])
            tally.cell(name, k, "marks real", cells[4], seeds_then_mean(r["marks_real"]))
            n = len(r["seeds"])
            tally.cell(name, k, "graders (threshold)", cells[5], seeds_then_mean(r["graders"]) + r["graders_threshold"], ["v"] * (len(seeds_then_mean(r["graders"]))) + ["t"] * n)
            tally.cell(name, k, "best (threshold)", cells[6], seeds_then_mean(r["best"]) + r["best_threshold"], ["v"] * (len(seeds_then_mean(r["best"]))) + ["t"] * n,
                       [None] * len(seeds_then_mean(r["best"])) + [flat_top(x) for x in ns])
            tally.cell(name, k, "cldice own / graders", cells[7], [float(np.mean(r["cldice_own"])), float(np.mean(r["cldice_graders"]))])
            tally.cell(name, k, "cl-rec / cl-prec graders", cells[8], [float(np.mean(r["cl_recall_graders"])), float(np.mean(r["cl_precision_graders"]))])
        facts.setdefault("rows_missing_in_report", {})[test] = sorted(set(rows) - seen)
        facts.setdefault("rows_only_in_report", {})[test] = sorted(seen - set(rows) - {"filter"})

        # against the bar
        name = f"against the bar, {test}"
        null, earlier, stroke = rows.get("nullcurves"), rows.get("kreitner"), rows.get("kreitnerstroke")
        against = {}
        for cells in bar[0]["rows"]:
            k = key_of(cells[0])
            last = cells[-1]
            if k in M.BAR:
                s = M.between_seeds(k, test)
                tally.cell(name, k, "first cell", cells[0], [s["n_seeds"]] if k != "kreitner" else [2024, s["n_seeds"]])
                tally.cell(name, k, "two trainings apart", last, [pts(abs(s["row"])), pts(abs(s["graders"]))])
                continue
            r = rows[k]
            a = {"filter_val_own": np.mean(r["own_val"]) - flt["val"], "filter_val_graders": np.mean(r["graders_val"]) - flt["val"],
                 "filter_whole_own": np.mean(r["own"]) - flt["whole"], "filter_whole_graders": np.mean(r["graders"]) - flt["whole"],
                 "null_own": np.mean(r["own"]) - np.mean(null["own"]), "null_graders": np.mean(r["graders"]) - np.mean(null["graders"]),
                 "earlier_own": np.mean(r["own"]) - np.mean(earlier["own"]), "earlier_graders": np.mean(r["graders"]) - np.mean(earlier["graders"])}
            if stroke:
                a["stroke_own"], a["stroke_graders"] = np.mean(r["own"]) - np.mean(stroke["own"]), np.mean(r["graders"]) - np.mean(stroke["graders"])
            against[k] = {kk: float(vv) for kk, vv in a.items()}
            tally.cell(name, k, "minus filter (validation part)", cells[1], [pts(a["filter_val_own"]), pts(a["filter_val_graders"])])
            tally.cell(name, k, "minus null set", cells[2], [pts(a["null_own"]), pts(a["null_graders"])])
            tally.cell(name, k, "minus earlier simulator", cells[3], [pts(a["earlier_own"]), pts(a["earlier_graders"])])
            if stroke:
                tally.cell(name, k, "minus stroke labels", cells[4], [pts(a["stroke_own"]), pts(a["stroke_graders"])])
            s = M.between_seeds(k, test)
            tally.cell(name, k, "two trainings apart", last, [] if s is None else [pts(abs(s["row"])), pts(abs(s["graders"]))])
        facts.setdefault("against", {})[test] = against


def deep_tables(tabs: list, tally: Tally, facts: dict) -> None:
    test = "rose1_dvc"
    main = [t for t in tabs if t["heading"].startswith("ROSE-1 deep") and len(t["header"]) == 10]
    sweep = [t for t in tabs if t["heading"].startswith("ROSE-1 deep") and t["header"][1] == "0.05"]
    assert len(main) == 1 and len(sweep) == 1
    flt = M.filter_row(test)
    name = "ROSE-1 deep, main table"
    deep = {}
    for cells in main[0]["rows"]:
        k = key_of(cells[0])
        if k == "filter":
            tally.cell(name, k, "own", cells[1], [flt["whole"]])
            tally.cell(name, k, "validation part", cells[2], [flt["val"]])
            tally.cell(name, k, "cl-rec3 / cl-rec1 / cl-prec3", cells[6], [flt["cl_recall"], flt["cl_recall_t1"], flt["cl_precision"]])
            tally.cell(name, k, "marks image / zone", cells[7], [flt["marks_real"], flt["zone_pred_fraction"]])
            tally.cell(name, k, "share of marks in zone", cells[8], [flt["share_in_zone_colleagues_formula"]])
            continue
        n = M.of(k, test)[0]
        d, s = n.doc, n.rec["summary"]
        b, g = d["best_tried"], d["graders_exact"]
        share = d["own_share_of_marks_in_zone_colleagues_formula"]
        deep[k] = {"own": float(n.own.mean()), "threshold": n.thr, "own_val": float(n.own[n.is_val].mean()), "largest_output": d["largest_output_on_real"], "best_tried": b["cl_f1"],
                   "best_tried_threshold": b["threshold"], "graders": g["cl_f1"], "graders_threshold": g["threshold"], "graders_marks": g["pred_fraction"],
                   "cl_recall": s["cl_recall"]["mean"], "cl_recall_t1": s["cl_recall_t1"]["mean"], "cl_precision": s["cl_precision"]["mean"],
                   "marks_real": s["pred_fraction"]["mean"], "marks_zone": s["zone_pred_fraction"]["mean"], "share_in_zone_colleagues_formula": share,
                   "share_in_zone_exact": d["own_share_of_marks_in_zone_exact"], "marks_own": d["own"]["val"]["marks"], "label_own": d["own"]["val"]["label"],
                   "marks_train": d["own"].get("train", {}).get("marks"), "label_train": d["own"].get("train", {}).get("label"),
                   "select_score": n.rec["select_score"], "graders_mark": n.label_fraction, "zone_fraction": s["zone_fraction"]["mean"],
                   "zone_cl_precision": s["zone_cl_precision"]["mean"], "set_label_fraction": n.rec["sim_label_fraction"],
                   "sweep": {str(x["threshold"]): x["cl_f1"] for x in d["sweep"]}, "own_grid_scores": d["own"]["scores_over_the_grid"],
                   "graders_val": g["primary_validation_part"]}
        tally.cell(name, k, "own (threshold)", cells[1], [n.own.mean(), n.thr])
        tally.cell(name, k, "validation part", cells[2], [n.own[n.is_val].mean()])
        tally.cell(name, k, "largest output", cells[3], [d["largest_output_on_real"]])
        tally.cell(name, k, "best tried (threshold)", cells[4], [b["cl_f1"], b["threshold"]])
        tally.cell(name, k, "at the graders' grown lines (threshold; marks)", cells[5], [g["cl_f1"], g["threshold"], g["pred_fraction"]], ["v", "t", "v"])
        tally.cell(name, k, "cl-rec3 / cl-rec1 / cl-prec3", cells[6], [s["cl_recall"]["mean"], s["cl_recall_t1"]["mean"], s["cl_precision"]["mean"]])
        tally.cell(name, k, "marks image / zone", cells[7], [s["pred_fraction"]["mean"], s["zone_pred_fraction"]["mean"]])
        tally.cell(name, k, "share of marks in zone", cells[8], [share])
        tally.cell(name, k, "own pictures (label); cl-F1 there", cells[9], [d["own"]["val"]["marks"], d["own"]["val"]["label"], n.rec["select_score"]])
    facts["deep"] = deep
    facts["deep_filter"] = {k: v for k, v in flt.items() if k != "record"}
    ths = [float(x) for x in sweep[0]["header"][1:]]
    for cells in sweep[0]["rows"]:
        k = key_of(cells[0])
        d = M.of(k, test)[0].doc
        by = {x["threshold"]: x["cl_f1"] for x in d["sweep"]}
        for t, c in zip(ths, cells[1:]):
            tally.cell("ROSE-1 deep, over the thresholds", k, str(t), c, [by[t]])


def yardstick_table(tabs: list, tally: Tally, facts: dict) -> None:
    tab = [t for t in tabs if t["heading"].startswith("The yardstick")]
    assert len(tab) == 1
    yard = {}
    for cells in tab[0]["rows"]:
        k, test = key_of(cells[0]), cells[1]
        s = M.between_seeds(k, test)
        mine = M.of(k, test)
        yard[f"{k}|{test}"] = {r: s[r] for r in M.ALL_READINGS}
        name = "the yardstick"
        tally.cell(name, f"{k} {test}", "seeds", cells[2], [n.seed for n in mine])
        tally.cell(name, f"{k} {test}", "marks real", cells[3], seeds_then_mean([n.own_fraction for n in mine]))
        for r, c in zip(M.READINGS, (cells[4], cells[5], cells[6], cells[7])):
            col = {"row": 4, "equal": 5, "graders": 6, "best": 7}[r]
            tally.cell(name, f"{k} {test}", r, cells[col], [pts(abs(s[r]))])
    facts["yardstick"] = yard
    want = sorted(f"{t}|{test}" for test in M.MASK_TESTS for t in M.tags_of(test) if len(M.of(t, test)) > 1)
    facts["yardstick_rows_missing_in_report"] = sorted(set(want) - set(yard))


def pair_cells(tally: Tally, name: str, row: str, cells: list, p: dict) -> None:
    def rng(r: str) -> list:
        v = p[r]
        return [pts(v["mean"])] + ([pts(v["min"]), pts(v["max"])] if v["n"] > 1 else [])
    tally.cell(name, row, "seeds a x b", cells[2], [p["n_a"], p["n_b"]])
    tally.cell(name, row, "marks real a / b", cells[3], seeds_then_mean(p["marks_real_a"]) + seeds_then_mean(p["marks_real_b"]))
    tally.cell(name, row, "own thresholds", cells[4], rng("row"))
    tally.cell(name, row, "equal marked fractions", cells[5], rng("equal"))
    tally.cell(name, row, "graders' fraction", cells[6], rng("graders"))
    tally.cell(name, row, "best single threshold", cells[7], rng("best"))
    tally.cell(name, row, "validation part", cells[8], rng("row_val") + rng("graders_val"))
    sp = p["spread"]
    tally.cell(name, row, "two trainings of one set", cells[9], [pts(sp["row"]), pts(sp["graders"])], ["a", "a"])


def strip_p(p: dict) -> dict:
    return {k: v for k, v in p.items() if k not in ("pairings",)} | {"pairings": [{k: round(v, 6) for k, v in q.items()} for q in p["pairings"]]}


def question_tables(tabs: list, tally: Tally, facts: dict) -> None:
    q = facts.setdefault("questions", {})
    # Q1
    tab = [t for t in tabs if t["heading"].startswith("Q1.")]
    assert len(tab) == 1
    q["Q1"] = {}
    for cells in tab[0]["rows"]:
        a, b = re.findall(r"`([^`]+)`", cells[0])
        p = M.set_pair(a, b, cells[1])
        q["Q1"][f"{a}|{b}"] = strip_p(p)
        pair_cells(tally, "Q1 pairs", f"{a} minus {b}", cells, p)
    # Q2
    tabs2 = [t for t in tabs if t["heading"].startswith("Q2.")]
    assert len(tabs2) == 8, len(tabs2)
    order = [("octa500_3m", "inner"), ("rose1_svc", "svc"), ("giarratano", "svc"), ("octa500_3m", "svc")]
    q["Q2"] = {}
    for (test, slab), dt, pt in zip(order, tabs2[0::2], tabs2[1::2]):
        key = f"{test}|{slab}"
        q["Q2"][key] = {"designs": {}, "pairs": {}}
        for cells in dt["rows"]:
            d = cells[0]
            tag = f"r2_{d}_loss_{slab}"
            r = M.set_row(tag, test)
            s = M.between_seeds(tag, test)
            q["Q2"][key]["designs"][d] = {k: r[k] for k in ("own", "marks_real", "graders", "best", "graders_exact", "marks_own", "label_own", "marks_train", "label_train", "set_label_fraction", "own_val", "graders_val")}
            name = f"Q2 designs, {test} ({slab})"
            tally.cell(name, d, "seeds", cells[1], r["seeds"])
            tally.cell(name, d, "own", cells[2], seeds_then_mean(r["own"]))
            tally.cell(name, d, "marks real", cells[3], seeds_then_mean(r["marks_real"]))
            tally.cell(name, d, "graders", cells[4], seeds_then_mean(r["graders"]))
            tally.cell(name, d, "best", cells[5], seeds_then_mean(r["best"]))
            tally.cell(name, d, "two trainings apart", cells[6], [pts(abs(s["row"])), pts(abs(s["graders"]))])
        for cells in pt["rows"]:
            a, b = cells[0].split(" minus ")
            p = M.set_pair(f"r2_{a}_loss_{slab}", f"r2_{b}_loss_{slab}", test)
            q["Q2"][key]["pairs"][f"{a}|{b}"] = strip_p(p)
            pair_cells(tally, f"Q2 pairs, {test} ({slab})", f"{a} minus {b}", cells, p)
    # Q3, Q4, Q5
    for qn in ("Q3", "Q4", "Q5"):
        tab = [t for t in tabs if t["heading"].startswith(qn + ".")]
        assert len(tab) == 1, (qn, len(tab))
        q[qn] = {}
        for cells in tab[0]["rows"]:
            a, b = re.findall(r"`([^`]+)`", cells[0])
            p = M.set_pair(a, b, cells[1])
            q[qn][f"{a}|{b}|{cells[1]}"] = strip_p(p)
            pair_cells(tally, f"{qn} pairs", f"{a} minus {b} on {cells[1]}", cells, p)


def main() -> int:
    text = REPORT.read_text()
    tabs = parse_tables(text)
    tally, facts = Tally(), {}
    test_tables(tabs, tally, facts)
    deep_tables(tabs, tally, facts)
    yardstick_table(tabs, tally, facts)
    question_tables(tabs, tally, facts)
    done = {"What was run": "not a table of results (the plan)", "What the networks get wrong on real images": "v8_wrong.py", "Files": "not a table of results"}
    facts["tables_in_the_report"] = [{"heading": t["heading"], "columns": len(t["header"]), "rows": len(t["rows"])} for t in tabs]
    total = {k: sum(t[k] for t in tally.tables.values()) for k in ("cells", "numbers", "A", "B", "T", "C", "cells_agree")}
    out = {"report": str(REPORT), "report_bytes": len(text), "tables": tally.tables, "total": total, "differences": tally.diffs, "facts": facts, "other_tables": done}
    (L.OUT / "v1_tables.json").write_text(json.dumps(out, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))
    for k, t in tally.tables.items():
        print(f"{k}: cells {t['cells']} (agree {t['cells_agree']}), numbers {t['numbers']}: A {t['A']} B {t['B']} T {t['T']} C {t['C']}")
    print("TOTAL", total)
    for d in tally.diffs:
        print("DIFF", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
