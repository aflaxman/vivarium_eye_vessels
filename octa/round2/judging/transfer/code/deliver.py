"""The summary that the coordinator's script reads, from results.json (nothing is computed here).

    python -I deliver.py [--check]

Prints `structured` of results.json (results_path, table, questions, not_run, verdict) as one JSON document and
writes it to out/structured.json. --check also says what would make it unfit to send: a placeholder that was
not filled, a question without an answer, a word for "carried" that the form does not have.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CARRIED = ("yes", "in sign only", "no", "not run")
ROW_KEYS = ("set", "test", "seeds", "score_at_its_threshold", "score_at_the_graders_fraction", "marks_on_own_pictures_and_on_real", "against_filter", "against_null",
            "against_earlier_simulator")


def f3(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def pts(x) -> str:
    return "-" if x is None else f"{100.0 * x:+.1f}"


def seeds(values, fmt=f3) -> str:
    values = list(values)
    if len(values) == 1:
        return fmt(values[0])
    return " / ".join(fmt(v) for v in values) + f" (mean {fmt(sum(values) / len(values))})"


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def compact_rows(doc: dict) -> list[dict]:
    """The rows of the summary in a shorter wording than report.py's (the same numbers, from the same tables of results.json):
    what is sent to the coordinator's script, where every character is typed over by hand."""
    out = []
    for test in ("octa500_3m", "rose1_svc", "giarratano"):
        t = doc["tests"][test]
        flt = t["filter"]
        for tag in t["order"]:
            r = t["sets"][tag]
            if not tag.startswith("r2_"):
                continue
            a = r["against"]
            slab = "; ".join(w for w in r["warnings"] if "slab" in w)
            out.append({
                "set": tag, "test": test + (f" ({slab})" if slab else ""), "seeds": ", ".join(str(x) for x in r["seeds"]),
                "score_at_its_threshold": f"Dice {seeds(r['own'])} at {' / '.join(str(x) for x in r['thresholds'])}",
                "score_at_the_graders_fraction": f"Dice {seeds(r['graders'])} at thresholds {' / '.join(f'{x:.4f}' for x in r['graders_threshold'])}; best single threshold: mean {f3(mean(r['best']))}",
                "marks_on_own_pictures_and_on_real": f"means over the seeds: own pictures {f3(mean(r['marks_own_pictures']))} (its label there {f3(mean(r['label_on_own_pictures']))}); real images {f3(mean(r['marks_real']))} (graders {f3(r['graders_mark'])})",
                "against_filter": (f"validation part (filter {f3(flt['validation_part'])}): {pts(a['filter_validation_part_own'])} points at its threshold, {pts(a['filter_validation_part_graders'])} at the graders' fraction; "
                                   f"whole development part, filter optimistic: {pts(a['filter_whole_own'])}, {pts(a['filter_whole_graders'])}"),
                "against_null": f"{pts(a['null_own'])} points at its threshold, {pts(a['null_graders'])} at the graders' fraction",
                "against_earlier_simulator": (f"{pts(a['earlier_own'])} points at its threshold, {pts(a['earlier_graders'])} at the graders' fraction"
                                              + (f"; against its pictures with stroke labels {pts(a['stroke_own'])}, {pts(a['stroke_graders'])}" if a.get("stroke_own") is not None else "")),
            })
    d = doc["tests"]["rose1_dvc"]
    flt, null, earlier = d["filter"], d["sets"]["nullcurves"], d["sets"]["kreitner"]
    for tag in d["order"]:
        r = d["sets"][tag]
        if not tag.startswith("r2_"):
            continue
        out.append({
            "set": tag, "test": "rose1_dvc", "seeds": ", ".join(str(x) for x in r["seeds"]),
            "score_at_its_threshold": f"cl-F1@3 {f3(r['own'])} at {r['threshold']}" + (", THE END OF THE HARNESS'S GRID" if r["threshold_at_an_end_of_the_grid"] else ""),
            "score_at_the_graders_fraction": (f"cl-F1@3 {f3(r['graders']['cl_f1'])} at {r['graders']['threshold']:.4f} (the fraction of the graders' grown lines); best threshold tried beyond the grid "
                                              f"{f3(r['best_tried']['cl_f1'])} at {r['best_tried']['threshold']}; largest output {f3(r['largest_output_on_real'])} (no ceiling)"),
            "marks_on_own_pictures_and_on_real": (f"own pictures {f3(r['marks_own_pictures'])} (its grown label there {f3(r['label_on_own_pictures'])}); real images {f3(r['marks_real'])}, of the labelled zone "
                                                  f"{f3(r['marks_in_zone'])} (graders' grown lines {f3(r['graders_mark_grown'])}); {f3(r['share_of_marks_in_zone'])} of its marks lie in the zone, which is {f3(r['zone_fraction'])} of an image"),
            "against_filter": f"cl-F1@3, validation part (filter {f3(flt['validation_part'])}): {pts(r['own_validation_part'] - flt['validation_part'])} points; whole development part (filter {f3(flt['whole'])}): {pts(r['own'] - flt['whole'])}",
            "against_null": f"{pts(r['own'] - null['own'])} points (null set {f3(null['own'])}, which shows no deep slab; {f3(null['share_of_marks_in_zone'])} of its marks in the zone)",
            "against_earlier_simulator": f"{pts(r['own'] - earlier['own'])} points (earlier simulator {f3(earlier['own'])}, which shows another slab)",
        })
    return out


def main() -> int:
    doc = json.loads((HERE / "results.json").read_text())
    st = doc["structured"]
    if "--compact" in sys.argv:
        rows = compact_rows(doc)
        assert [(r["set"], r["test"].split(" ")[0]) for r in rows] == [(r["set"], r["test"].split(" ")[0]) for r in st["table"]]
        out = {"results_path": st["results_path"], "table": rows, "questions": st["questions"], "not_run": st["not_run"], "verdict": st["verdict"]}
        (HERE / "out" / "structured_compact.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        for r in rows:
            print(json.dumps(r, ensure_ascii=False))
        print(f"{len(rows)} rows, {sum(len(json.dumps(r)) for r in rows)} characters", file=sys.stderr)
        return 0
    out = {"results_path": st["results_path"], "table": [{k: r[k] for k in ROW_KEYS} for r in st["table"]],
           "questions": [{k: q[k] for k in ("question", "answer", "size_and_spread", "carried_by_the_evidence")} for q in st["questions"]],
           "not_run": st["not_run"], "verdict": st["verdict"]}
    text = json.dumps(out, indent=1, ensure_ascii=False)
    (HERE / "out" / "structured.json").write_text(text)
    print(text)
    if "--check" in sys.argv:
        faults = []
        if "not there yet" in text or "[[" in text or "]]" in text:
            faults.append("a placeholder is not filled")
        if "INTERIM" in text or "(Written when" in text:
            faults.append("an answer is still marked as interim")
        for q in out["questions"]:
            if not q["answer"] or not q["size_and_spread"]:
                faults.append(f"no answer or no size: {q['question'][:30]}")
            if q["carried_by_the_evidence"] not in CARRIED:
                faults.append(f"carried is {q['carried_by_the_evidence']!r}: {q['question'][:30]}")
        if len(out["questions"]) != 6:
            faults.append(f"{len(out['questions'])} questions")
        if not out["verdict"] or not out["not_run"]:
            faults.append("no verdict or no list of what was not run")
        print(f"\n{len(out['table'])} rows, {len(out['questions'])} questions, {len(out['not_run'])} items not run, {len(text)} characters; "
              + ("fit to send" if not faults else "NOT fit to send: " + "; ".join(faults)), file=sys.stderr)
        return 1 if faults else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
