"""The tables of the experiment, written from the records by code: tables.md and tables.json. No PyTorch.

    EVAL_PY -I -B code/tt_tables.py            (the queue calls it after every block)

The reading rule is tt_rule.py (addendum, section 4): this file only lays out what the records hold and what the rule
says of them. Nothing is formed across tests.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402
from tt_rule import cell, mean, read_pair, row_reads, sd  # noqa: E402

TEST_TITLE = {
    "octa500_3m": "OCTA-500 3 mm, large vessels (Dice, 10 validation eyes 10441 to 10450)",
    "giarratano": "Giarratano, every visible vessel (Dice, 9 validation regions 22 to 30)",
    "rose1_svc": "ROSE-1 superficial, thick vessels and thin lines (Dice, 5 validation images train_26 to train_30)",
    "rose1_dvc": "ROSE-1 deep, centre lines about the zone (cl-F1 within 3 px, 5 validation images train_26 to train_30)",
}
SHORT = {"octa500_3m": "OCTA-500 3 mm, large vessels", "giarratano": "Giarratano, every visible vessel", "rose1_svc": "ROSE-1 superficial", "rose1_dvc": "ROSE-1 deep"}
SCORE = {"dice": "Dice", "cl_f1": "cl-F1 within 3 px"}
NOT_CLEAN = {
    "giarratano": "The validation part of Giarratano is NOT clean for this project's pictures (the stroke of an 'all' label was fitted on regions 1 to 30); it is clean for THIS comparison, "
                  "because the three sets share one renderer and one label rule.",
    "rose1_svc": "The validation part of ROSE-1 is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the training folder); it is clean for THIS "
                 "comparison, because the three sets share one renderer and one label rule.",
    "rose1_dvc": "The validation part of ROSE-1 is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the training folder); it is clean for THIS "
                 "comparison, because the three sets share one renderer and one label rule.",
    "octa500_3m": "The validation eyes of OCTA-500 were not used to fit the renderer or a label rule of these sets.",
}


class _Names(dict):
    def __missing__(self, key: str) -> str:  # a root of a planted test is called by its own name
        return key


NAME = _Names({"U": "U", "S": "S", "Bs": "B\\*"})


def f4(x: float | None, sign: bool = False) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return f"{x:+.4f}" if sign else f"{x:.4f}"


def load_records() -> tuple[dict, str, dict, dict]:
    plan, sha = tt_plan.load()
    runs, refs = {}, {}
    for p in sorted(tt_plan.RUNS.glob("*.json")):
        rec = json.loads(p.read_text())
        if rec.get("addendum_sha256") != sha:
            raise SystemExit(f"{p} was made under another addendum; records of two sets of rules are not pooled")
        if rec.get("stage") == "reference":
            refs[(rec["test_set"], rec["seed"])] = rec
        else:
            runs[(rec["test_set"], rec["root"], rec["seed"])] = rec
    return plan, sha, runs, refs


def score_of(rec: dict, reading: int) -> float:
    key = rec["primary"]
    return rec["summary"][key]["mean"] if reading == 1 else rec["reading_2"]["summary"][key]["mean"]


def build() -> dict:
    plan, sha, runs, refs = load_records()
    doc: dict = {"addendum_sha256": sha, "written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "records": len(runs), "reference_records": len(refs),
                 "jobs_of_the_plan": len(tt_plan.jobs(plan)), "tests": {}}
    versions = {json.dumps(r["code_sha256"], sort_keys=True) for r in list(runs.values()) + list(refs.values())}
    doc["versions_of_the_code_among_the_records"] = len(versions)
    for test in plan["tests"]:
        floor = float(plan["floors"][test])
        primary = plan["primary"][test]
        block: dict = {"title": TEST_TITLE[test], "score": SCORE[primary], "floor": floor, "set": plan["set_of_test"][test], "roots": {}, "pairs": {}, "note": NOT_CLEAN[test]}
        for root in plan["roots"]:
            have = {seed: runs[(test, root, seed)] for seed in plan["seeds"] if (test, root, seed) in runs}
            entry: dict = {"tag": tt_plan.tag_of(plan, root, test), "seeds_done": sorted(have)}
            for reading in (1, 2):
                values = {s: score_of(r, reading) for s, r in have.items()}
                entry[f"reading_{reading}"] = {
                    "per_seed": {str(s): values.get(s) for s in plan["seeds"]}, "mean": mean(list(values.values())) if values else None, "sd": sd(list(values.values())) if len(values) > 1 else None,
                    "thresholds": {str(s): (r["threshold"] if reading == 1 else r["reading_2"]["threshold"]) for s, r in have.items()},
                    "end_of_grid": {str(s): bool(r["threshold_at_end_of_grid"] if reading == 1 else r["reading_2"]["threshold_at_end_of_grid"]) for s, r in have.items()},
                    "marked_fraction": {str(s): (r["summary"] if reading == 1 else r["reading_2"]["summary"])["pred_fraction"]["mean"] for s, r in have.items()},
                }
            entry["label_fraction_real"] = next((r["summary"]["label_fraction"]["mean"] for r in have.values()), None)
            entry["label_fraction_of_the_set"] = next((r["sim_label_fraction"] for r in have.values()), None)
            entry["ceiling"] = {str(s): bool(r["output_check"]["ceiling"]) for s, r in have.items()}
            entry["highest_output"] = {str(s): r["output_check"]["highest_output"] for s, r in have.items()}
            entry["pictures_with_nothing_marked"] = {str(s): int(r["output_check"]["pictures_with_nothing_marked"]) for s, r in have.items()}
            entry["train_time_s"] = {str(s): r.get("train_time_s") for s, r in have.items()}
            block["roots"][root] = entry
        for changed, base in plan["pairs"]:
            pair: dict = {}
            for reading in (1, 2):
                d = [score_of(runs[(test, changed, s)], reading) - score_of(runs[(test, base, s)], reading) for s in plan["seeds"] if (test, changed, s) in runs and (test, base, s) in runs]
                pair[f"reading_{reading}"] = cell(d, floor)
            pair["reads"] = read_pair(pair["reading_1"], pair["reading_2"])
            block["pairs"][changed] = pair
        block["reads"] = row_reads({k: v["reads"] for k, v in block["pairs"].items()})
        ref_plan = (plan.get("reference") or {}).get(test)
        if ref_plan:
            ref: dict = {"tag": ref_plan["tag"], "seeds": ref_plan["seeds"]}
            have = {s: refs[(test, s)] for s in ref_plan["seeds"] if (test, s) in refs}
            for reading in (1, 2):
                values = {s: score_of(r, reading) for s, r in have.items()}
                ref[f"reading_{reading}"] = {"per_seed": {str(s): values.get(s) for s in ref_plan["seeds"]}, "mean": mean(list(values.values())) if values else None,
                                              "thresholds": {str(s): (r["threshold"] if reading == 1 else r["reading_2"]["threshold"]) for s, r in have.items()},
                                              "end_of_grid": {str(s): bool(r["threshold_at_end_of_grid"] if reading == 1 else r["reading_2"]["threshold_at_end_of_grid"]) for s, r in have.items()}}
            known = ref_plan.get("validation_scores_reading_1")
            ref["known_before_reading_1"] = known
            ref["reading_1_mean_for_near"] = ref["reading_1"]["mean"] if ref["reading_1"]["mean"] is not None and len(have) == len(ref_plan["seeds"]) else (mean(known) if known else None)
            u = block["roots"]["U"]["reading_1"]
            if u["mean"] is not None and ref["reading_1_mean_for_near"] is not None:
                gap = u["mean"] - ref["reading_1_mean_for_near"]
                ref["U_minus_reference_reading_1"] = gap
                ref["near"] = abs(gap) <= float(plan["near_reference_floors"]) * floor
                u2, r2 = block["roots"]["U"]["reading_2"]["mean"], ref["reading_2"]["mean"]
                ref["U_minus_reference_reading_2"] = None if u2 is None or r2 is None else u2 - r2
            block["reference"] = ref
        doc["tests"][test] = block
    pictures = tt_plan.ROOT / "work" / "pictures.json"
    if pictures.exists():
        doc["pictures"] = json.loads(pictures.read_text())
    return doc


def seeds_text(per_seed: dict, marks: dict | None = None) -> str:
    return " / ".join(f4(v) + ("\\*" if marks and marks.get(k) else "") for k, v in per_seed.items())


def thresholds_text(r: dict) -> str:
    return " / ".join(f"{v:g}" + ("\\*" if r["end_of_grid"].get(k) else "") for k, v in r["thresholds"].items())


def markdown(doc: dict, plan: dict) -> str:
    roots, pairs = list(plan["roots"]), [a for a, _ in plan["pairs"]]
    out = ["# Tables: does the sunburst matter for pre-training?", "",
           f"Written by `code/tt_tables.py` from the records in `runs/` on {doc['written_utc']} UTC. Addendum SHA-256 `{doc['addendum_sha256']}`. "
           f"{doc['records']} of {doc['jobs_of_the_plan']} trainings have a record; {doc['reference_records']} reference readings; {doc['versions_of_the_code_among_the_records']} version(s) of the code among the records.",
           "",
           "U: the engine as it is. S: the studied closing stage. B\\*: the bound with a slack of 0.3, stopped at 40 rounds (under the slack the eye depends on the round at which the stage "
           "is stopped). Every network was trained on simulated pictures only, with no real label. Scored: the real VALIDATION parts alone. Reading 1: the threshold as the harness "
           "chooses it (on the simulated validation pictures, grid 0.05 to 0.95). Reading 2: the threshold with the best score on the real TRAINING part, on the wider grid. "
           "A star marks a threshold at the end of its grid. No number is formed across tests. A judgement is made by the rule of the addendum and by nothing else.", ""]
    out += ["## Summary", "", "| test | score, floor | " + " | ".join(NAME[r] for r in roots) + " | " + " | ".join(f"{NAME[p]} minus U" for p in pairs) + " | reads | existing set of the same recipe |",
            "|---|---|" + "---|" * (len(roots) + len(pairs) + 2)]
    for test, b in doc["tests"].items():
        def both(root: str) -> str:
            r1, r2 = b["roots"][root]["reading_1"], b["roots"][root]["reading_2"]
            return f"{f4(r1['mean'])} ({seeds_text(r1['per_seed'], r1['end_of_grid'])}); reading 2: {f4(r2['mean'])} ({seeds_text(r2['per_seed'], r2['end_of_grid'])})"

        def diff(changed: str) -> str:
            p = b["pairs"][changed]
            c1, c2 = p["reading_1"], p["reading_2"]
            if c1["reads"] is None:
                return f"{c1['why']}"
            return (f"{f4(c1['mean'], True)} (sd {f4(c1['sd'])}; {' / '.join(f4(x, True) for x in c1['d'])}); reading 2: {f4(c2['mean'], True)} (sd {f4(c2['sd'])}; "
                    f"{' / '.join(f4(x, True) for x in c2['d'])}): **{p['reads']}**")

        ref = b.get("reference")
        ref_text = "-" if not ref else (f"`{ref['tag']}`: {seeds_text(ref['reading_1']['per_seed'], ref['reading_1']['end_of_grid'])}; reading 2: "
                                        f"{seeds_text(ref['reading_2']['per_seed'], ref['reading_2']['end_of_grid'])}")
        out.append(f"| {SHORT[test]} | {b['score']}, {b['floor']:g} | " + " | ".join(both(r) for r in roots) + " | " + " | ".join(diff(p) for p in pairs) + f" | {b['reads'] or 'not yet'} | {ref_text} |")
    out += ["", "In a cell of a kind of trees: the mean of the training seeds (seed 0 / seed 1 / seed 2) in reading 1, then the same in reading 2. In a difference: the mean of the three "
            "per-seed differences (their standard deviation; the three), reading 1, then reading 2, then what the pair reads by the rule. In the last column: the trainings of the existing "
            "set that the grader stage's queue made (seeds 0 and 1 where there are two), scored on the same validation part.", "",
            "EVERY number of Giarratano and of ROSE-1, in this table and in the tables below, is of a validation part that is NOT clean for this project's pictures (the renderer's numbers were "
            "fitted on all 30 scans of the ROSE-1 training folder; the stroke of an 'all' label on Giarratano's regions 1 to 30). These parts are clean for THIS comparison, because the three "
            "sets of a test share one renderer and one label rule. No number here is of a test part.", ""]
    for test, b in doc["tests"].items():
        out += [f"## {b['title']}", "", f"Set recipe: `{b['set']}`. Floor of the rule: {b['floor']:g}. {b['note']}", ""]
        for reading, title in ((1, "Reading 1: threshold as the harness chooses it (simulated validation pictures)"), (2, "Reading 2: threshold from the real training part, wider grid")):
            out += [f"### {title}", "", "| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: " + f4(b['roots'][roots[0]].get('label_fraction_real')) + ") |",
                    "|---|---|---|---|---|---|---|---|---|"]
            for root, e in b["roots"].items():
                r = e[f"reading_{reading}"]
                out.append(f"| {NAME[root]} | `{e['tag']}` | {f4(r['mean'])} | " + " | ".join(f4(v) for v in r["per_seed"].values()) + f" | {f4(r['sd'])} | {thresholds_text(r)} | "
                           + " / ".join(f4(v) for v in r["marked_fraction"].values()) + " |")
            ref = b.get("reference")
            if ref:
                r = ref[f"reading_{reading}"]
                cells = [f4(r["per_seed"].get(str(s))) if str(s) in r["per_seed"] else "none" for s in plan["seeds"]]
                out.append(f"| existing set (trees of the engine, eyes 6301 to 6324) | `{ref['tag']}` | {f4(r['mean'])} | " + " | ".join(cells) + f" | - | {thresholds_text(r)} | - |")
            out += ["", "| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |", "|---|---|---|---|---|---|---|---|---|---|"]
            for changed, p in b["pairs"].items():
                c = p[f"reading_{reading}"]
                if c["reads"] is None:
                    out.append(f"| {NAME[changed]} minus U | " + " | ".join(f4(x, True) for x in c["d"] + [None] * (3 - len(c["d"]))) + f" | - | - | - | - | - | {c['why']} |")
                else:
                    out.append(f"| {NAME[changed]} minus U | " + " | ".join(f4(x, True) for x in c["d"]) + f" | {f4(c['mean'], True)} | {f4(c['sd'])} | {'yes' if c['one_sign'] else 'no'} | "
                               f"{'yes' if c['mean_above_spread'] else 'no'} | {'yes' if c['not_under_floor'] else 'no'} | {c['reads']} |")
            out.append("")
        reads = "; ".join(f"{NAME[k]} minus U: **{v['reads'] or 'not yet'}**" for k, v in b["pairs"].items())
        out += [f"By the rule (both readings, one direction): {reads}.", ""]
        e = b["roots"]
        out.append("Label fraction of the training pictures of the set (the target the network is trained on): " + ", ".join(f"{NAME[r]} {f4(e[r].get('label_fraction_of_the_set'))}" for r in e) + ".")
        ceil = [f"{NAME[r]} seed {s}" for r in e for s, v in e[r]["ceiling"].items() if v]
        nothing = [f"{NAME[r]} seed {s} ({v} pictures)" for r in e for s, v in e[r]["pictures_with_nothing_marked"].items() if v]
        out.append("Networks whose output has a ceiling on the validation pictures: " + (", ".join(ceil) if ceil else "none") + ". Networks that mark nothing on a validation picture at the harness's threshold: "
                   + (", ".join(nothing) if nothing else "none") + ".")
        ref = b.get("reference")
        if ref and "U_minus_reference_reading_1" in ref:
            out.append(f"U beside the existing set: U minus the existing set {f4(ref['U_minus_reference_reading_1'], True)} in reading 1"
                       + (f" and {f4(ref['U_minus_reference_reading_2'], True)} in reading 2" if ref.get("U_minus_reference_reading_2") is not None else "")
                       + f"; near means within {plan['near_reference_floors']:g} floors ({plan['near_reference_floors'] * b['floor']:g}) in reading 1: **{'near' if ref['near'] else 'NOT NEAR'}**.")
        out.append("")
    pic = doc.get("pictures")
    if pic:
        out += ["## The pictures of the three sets beside real pictures (no training)", "", pic.get("note", ""), "",
                "| quantity | real | U | S | B\\* | S minus U, eye by eye | B\\* minus U, eye by eye |", "|---|---|---|---|---|---|---|"]
        for row in pic["rows"]:
            out.append(f"| {row['quantity']} | {row['real']} | {row['U']} | {row['S']} | {row['Bs']} | {row.get('S_minus_U', '-')} | {row.get('Bs_minus_U', '-')} |")
        out.append("")
    return "\n".join(out) + "\n"


def main() -> int:
    doc = build()
    plan, _ = tt_plan.load()
    tt_plan.TABLES_JSON.write_text(json.dumps(doc, indent=1))
    tt_plan.TABLES_MD.write_text(markdown(doc, plan))
    print(f"{doc['written_utc']} tables written: {doc['records']} of {doc['jobs_of_the_plan']} trainings, {doc['reference_records']} reference readings -> {tt_plan.TABLES_MD}")
    for test, b in doc["tests"].items():
        print(f"  {SHORT[test]}: " + ", ".join(f"{r} {f4(e['reading_1']['mean'])}" for r, e in b["roots"].items()) + f"; reads: {b['reads'] or 'not yet'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
