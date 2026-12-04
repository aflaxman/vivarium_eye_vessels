"""Puts the answer together: the prose that the builder wrote (answer_prose.md) with the tables set in by code.

    python3 -I -B fr_answer.py            writes ../answer.md from ../answer_prose.md, ../results.json, ../diagnosis.json, ../check.json

A line of the prose that is exactly one of the marks below is replaced by a table made from the JSON files, so that
no number of a table is typed by hand:

    <<OVERVIEW>>                  start minus scratch under each variant, every test and k
    <<DIAGNOSIS>>                 the diagnosis over all tests and k (from diagnosis.json)
    <<CURVES>>                    the loss over the run of the planted cells (first test's constants) and of the variants beside them
    <<CELL test k>>               scores and differences of one test and k
    <<FIT test k>>                the handicap signs of one test and k
    <<EFFECT test k>>             what a variant does to a run
    <<PAIRS test k>>              one pre-trained start minus another
    <<STATEMENTS test k>>         the statements of addendum 5.4, as fr_tables.py computed them
    <<OVERK>>                     carried over k
    <<BASE>>                      the first test's cells made again
    <<CHECK>>                     the second computation, the audit of the records, how the queue ran
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

BUILD = Path(__file__).resolve().parent.parent
NAMES = {"scratch": "from scratch", "nullcurves": "null set (random curves)", "kreitner": "earlier simulator (Kreitner et al. 2024)"}
TESTS = {"rose1_svc": "ROSE-1 superficial", "giarratano": "Giarratano", "octa500_3m": "OCTA-500 3 mm", "rose1_dvc": "ROSE-1 deep"}


def name(init: str) -> str:
    return NAMES.get(init, f"`{init}` ‡")


def f(x: float | None, signed: bool = False) -> str:
    return "-" if x is None else (f"{x:+.3f}" if signed else f"{x:.3f}")


def pm(row: dict | None) -> str:
    return "not run" if row is None else f"{f(row['mean'])} ± {f(row['sd'])}"


def dr(row: dict | None, dagger: bool = False) -> str:
    if row is None:
        return "not run"
    if row["mean"] is None:
        return "no record"
    return f"{f(row['mean'], True)} ± {f(row['sd'])} → **{row['reading']}**" + (" †" if dagger else "")


def block_of(doc: dict, test: str, k: int) -> dict:
    return next(b for b in doc["blocks"] if b["test"] == test and b["k"] == k)


def overview(doc: dict) -> list[str]:
    out = ["| test | k | start | FIRST TEST (start 0.0003) | RATE (start 0.002) | LONG (4 x steps) | share of the first test's deficit gone: RATE / LONG |", "|---|---|---|---|---|---|---|"]
    for b in doc["blocks"]:
        ts = {(r["variant"], r["a"]): r for r in b["to_scratch"]}
        for st in b["statements"]:
            i = st["init"]
            shares = " / ".join("-" if v not in st["variants"] or st["variants"][v]["share_of_the_first_tests_deficit_that_is_gone"] is None
                                else f"{st['variants'][v]['share_of_the_first_tests_deficit_that_is_gone']:.0%}" for v in ("rate", "long"))
            out.append(f"| {TESTS[b['test']]} | {b['k']} | {name(i)} | {dr(ts.get(('first', i)))} | {dr(ts.get(('rate', i)))} | {dr(ts.get(('long', i)))} | {shares} |")
    return out


def cell(doc: dict, test: str, k: int) -> list[str]:
    b = block_of(doc, test, k)
    by = {(r["who"], r["init"]): r for r in b["scores"]}
    ts = {(r["variant"], r["a"]): r for r in b["to_scratch"]}
    has_long, has_slow = "long" in b["variants"], "slow" in b["variants"]
    head = "| start | FIRST TEST: score | minus scratch | RATE: score | minus scratch |" + (" LONG: score | minus scratch |" if has_long else "") + (" † first test's start minus SLOW scratch |" if has_slow else "")
    out = [head, "|---|---|---|---|---|" + ("---|---|" if has_long else "") + ("---|" if has_slow else "")]
    for i in b["inits"]:
        if i == "scratch":
            row = f"| from scratch | {pm(by.get(('first', i)))} (0.002) | | {pm(by.get(('base', i)))} (0.002; made again) | |"
            if has_long:
                row += f" {pm(by.get(('long', i)))} | |"
            if has_slow:
                row += f" SLOW scratch (0.0003): {pm(by.get(('slow', i)))} |"
        else:
            row = f"| {name(i)} | {pm(by.get(('first', i)))} | {dr(ts.get(('first', i)))} | {pm(by.get(('rate', i)))} | {dr(ts.get(('rate', i)))} |"
            if has_long:
                row += f" {pm(by.get(('long', i)))} | {dr(ts.get(('long', i)))} |"
            if has_slow:
                row += f" {dr(ts.get(('equal_low_rate', i)), dagger=True)} |"
        out.append(row)
    return out


def fit(doc: dict, test: str, k: int) -> list[str]:
    b = block_of(doc, test, k)
    ts = {(r["variant"], r["a"]): r for r in b["to_scratch"]}
    variants = ["first"] + [v for v in ("rate", "long") if v in b["variants"]]
    words = {"first": "FIRST TEST", "rate": "RATE", "long": "LONG"}
    out = ["| start | " + " | ".join(f"{words[v]}: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw" for v in variants) + " |",
           "|---|" + "---|---|---|" * len(variants)]
    for i in b["inits"][1:]:
        cells = []
        for v in variants:
            r = ts.get((v, i))
            if r is None or r["mean"] is None:
                cells += ["-", "-", "-"]
            else:
                cells += [f(r["loss_mean"], True), f(r["fit_mean"], True), ("YES" if r["loss_higher_in_every_draw"] else "no") + " / " + ("YES" if r["fit_lower_in_every_draw"] else "no")]
        out.append(f"| {name(i)} | " + " | ".join(cells) + " |")
    return out


def effect(doc: dict, test: str, k: int) -> list[str]:
    b = block_of(doc, test, k)
    out = ["| run | variant | minus | validation score: difference → reading | on its training images | end loss |", "|---|---|---|---|---|---|"]
    for e in b["effects"]:
        minus = "the first test's run of the same start" if e["between_experiments"] else "base (made again here)"
        out.append(f"| {name(e['init']) if e['init'] != 'scratch' else 'from scratch'} | {e['variant'].upper()} | {minus} | "
                   f"{dr(e, dagger=e['between_experiments'])} | {f(e['fit_mean'], True)} | {f(e['loss_mean'], True)} |")
    return out


def pairs(doc: dict, test: str, k: int) -> list[str]:
    b = block_of(doc, test, k)
    ps = {(r["variant"], r["a"], r["b"]): r for r in b["pairs"]}
    variants = ["first"] + [v for v in ("rate", "long") if any(r["variant"] == v for r in b["pairs"])]
    words = {"first": "FIRST TEST", "rate": "RATE", "long": "LONG"}
    out = ["| a minus b | " + " | ".join(words[v] for v in variants) + " |", "|---|" + "---|" * len(variants)]
    for a, b_ in dict.fromkeys((r["a"], r["b"]) for r in b["pairs"]):
        out.append(f"| {name(a)} minus {name(b_)} | " + " | ".join(dr(ps.get((v, a, b_))) for v in variants) + " |")
    return out


def statements(doc: dict, test: str, k: int) -> list[str]:
    b = block_of(doc, test, k)
    out = []
    for st in b["statements"]:
        if not st["variants"]:
            continue
        line = f"- {name(st['init'])}: "
        for v, x in st["variants"].items():
            said = x["statement"].replace("to from scratch", "to training from scratch").replace("BELOW from scratch", "BELOW training from scratch").replace("above from scratch", "above training from scratch")
            line += f"{v.upper()}: {said}. "  # the table maker's sentence, with 'from scratch' set into English; no number and no reading is touched
        if st["variants_agree"] is not None:
            line += "The two variants agree." if st["variants_agree"] else "THE TWO VARIANTS DO NOT AGREE."
        out.append(line)
    h = b.get("handicap")
    if h is not None:
        out.append(f"- Was the handicap real here (addendum 5.4)? **{h['verdict']}.**" + ("" if h["a"] is None else f" (a) SLOW minus base from scratch reads {h['slow']} ({f(h['slow_mean'], True)}); "
                   f"(b) {h['starts_mended']} of {h['n_starts']} starts are mended under RATE."))
    return out


def over_k(doc: dict) -> list[str]:
    out = ["| test | variant | a minus b | k = 1 | k = 20 | over k |", "|---|---|---|---|---|---|"]
    for o in doc["over_k"]:
        if o["variant"] == "first" or len(o["readings"]) < 2:
            continue
        r = {int(k): v for k, v in o["readings"].items()}
        out.append(f"| {TESTS[o['test']]} | {o['variant'].upper()} | {name(o['a'])} minus {name(o['b']) if o['b'] != 'scratch' else 'from scratch'} | {r.get(1, '-')} | {r.get(20, '-')} | {o['over_k']} |")
    return out


def base(doc: dict) -> list[str]:
    out = ["| test | k | start | draw | made again here | the first test's record |", "|---|---|---|---|---|---|"]
    for b in doc["blocks"]:
        for r in b["reproduced"]:
            out.append(f"| {TESTS[b['test']]} | {b['k']} | {name(r['init']) if r['init'] != 'scratch' else 'from scratch'} | {r['draw']} | " + ("not made" if not r["made"] else f"{r['score']:.6f}") + " | "
                       + ("-" if r["identical"] is None else "IDENTICAL in every number" if r["identical"] else f"DIFFERENT ({r['first_test_score']:.6f}; fields {r['fields_that_differ']})") + " |")
    return out


def curves(doc: dict) -> list[str]:
    out = ["| test, k | run | steps | rate | mean loss in the 1st | 2nd | 3rd | 4th | 5th fifth of the steps | 19th twentieth | 20th twentieth |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for b in doc["blocks"]:
        for r in b["scores"]:
            cv = r.get("curve")
            if not cv:
                continue
            fifths = [sum(cv[i * 4:(i + 1) * 4]) / 4 for i in range(5)]
            who = {"base": "first test's constants (base)", "rate": "RATE", "long": "LONG", "slow": "SLOW"}[r["who"]]
            out.append(f"| {TESTS[b['test']]}, {b['k']} | {who}, {name(r['init']) if r['init'] != 'scratch' else 'from scratch'}" + (f" ({r['n']} draw{'s' if r['n'] > 1 else ''})" if r["n"] < 3 else "")
                       + f" | {r['steps']} | {r['lr']:g} | " + " | ".join(f(x) for x in fifths) + f" | {f(cv[18])} | {f(cv[19])} |")
    return out


def diagnosis() -> list[str]:
    d = json.loads((BUILD / "diagnosis.json").read_text())
    out = ["| test | k | end loss HIGHER than from scratch | score on the trained images LOWER | validation score LOWER | all three | validation score HIGHER |", "|---|---|---|---|---|---|---|"]
    for o in d["over"]:
        out.append(f"| {TESTS[o['test']]} | {o['k']} | {o['higher_end_loss_in_every_draw']} of 4 | {o['lower_trained_score_in_every_draw']} of 4 | {o['lower_validation_score_in_every_draw']} of 4 | "
                   f"{o['all_three_together']} of 4 | {o['higher_validation_score_in_every_draw']} of 4 |")
    return out


def check() -> list[str]:
    c = json.loads((BUILD / "check.json").read_text())
    rec, sc, q, bc = c["records"], c["second_computation"], c["queue"], c["base_cells"]
    return [f"- Records: {rec['sound']} of {rec['cells_of_the_plan']} cells of the plan have a sound record ({rec['files']} files; missing: {len(rec['missing'])}; not sound: {len(rec['not_sound'])}); "
            f"{rec['versions_of_the_code']} version of the code among them. Each was checked for the addendum's SHA-256, the scored images (exactly the validation part), the trained images (the draw, of the training part), "
            "steps, rate, seed, threads, window and batch by its variant, the saved network, the losses of every step, and that no network was kept.",
            f"- `base` cells: {bc['identical_to_the_first_tests_record']} of {bc['made']} are the first test's record again, field by field (25 fields, the per-image scores of both grids among them).",
            f"- Second computation (`code/fr_check.py`, which shares no code with the table maker and writes the rule out again): {sc['scores_agree']} of {sc['scores']} score rows, {sc['differences_agree']} of {sc['differences']} "
            f"paired differences and {sc['readings_agree']} of {sc['differences']} readings agree with `results.json`" + ("." if not sc["disagreements"] else f"; DISAGREEMENTS: {sc['disagreements']}."),
            f"- The queue: {q['ok']} of {q['jobs_run']} jobs ended in order, {len(q['failed'])} failed, {q['gave_way']} gave way to another queue in their first seconds, {q['busy']} found the machine busy; "
            f"{q['wall_minutes_of_the_jobs']} minutes of jobs; jobs beside which another process with PyTorch was seen: {len(q['jobs_with_another_pytorch_process_seen_beside'])}.",
            f"- Files under this folder that could hold a network or a picture (.pt, .pth, .npy, .npz, .png, .tif, .bmp): {len(c['files_that_could_hold_a_network_or_a_picture'])}."]


def main() -> int:
    doc = json.loads((BUILD / "results.json").read_text())
    prose = (BUILD / "answer_prose.md").read_text().splitlines()
    out = []
    for line in prose:
        mark = line.strip()
        if mark.startswith("<<") and mark.endswith(">>"):
            parts = mark[2:-2].split()
            what = parts[0]
            if what == "OVERVIEW":
                out += overview(doc)
            elif what == "DIAGNOSIS":
                out += diagnosis()
            elif what == "CURVES":
                out += curves(doc)
            elif what == "OVERK":
                out += over_k(doc)
            elif what == "BASE":
                out += base(doc)
            elif what == "CHECK":
                out += check()
            elif what in ("CELL", "FIT", "EFFECT", "PAIRS", "STATEMENTS"):
                fn = {"CELL": cell, "FIT": fit, "EFFECT": effect, "PAIRS": pairs, "STATEMENTS": statements}[what]
                out += fn(doc, parts[1], int(parts[2]))
            else:
                raise ValueError(f"unknown mark {mark}")
        else:
            out.append(line)
    (BUILD / "answer.md").write_text("\n".join(out) + "\n")
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} wrote {BUILD / 'answer.md'} ({len(out)} lines) from results.json of {doc['written_utc']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
