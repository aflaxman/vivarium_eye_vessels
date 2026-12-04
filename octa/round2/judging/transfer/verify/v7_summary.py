"""Task 1: the 29 rows of the summary that the colleague sent (transfer/out/structured_compact.json), number by number,
against my own readings; and that the answers of the summary are the answers of results.md.

    eval/venv/bin/python -I v7_summary.py        -> out/v7_summary.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402
import model as M  # noqa: E402
import v1_tables as T1  # noqa: E402

pts = T1.pts


def main() -> int:
    c = json.loads((L.T / "out" / "structured_compact.json").read_text())
    tally = T1.Tally()
    name = "the summary's rows"
    flt = {t: M.filter_row(t) for t in M.MASK_TESTS + ["rose1_dvc"]}
    rows = {t: {tag: M.set_row(tag, t) for tag in M.tags_of(t)} for t in M.MASK_TESTS}
    for r in c["table"]:
        tag, test = r["set"], r["test"].split(" ")[0]
        rid = f"{tag} on {test}"
        if test != "rose1_dvc":
            s = rows[test][tag]
            f = flt[test]
            null, earlier, stroke = rows[test]["nullcurves"], rows[test]["kreitner"], rows[test].get("kreitnerstroke")
            n = len(s["seeds"])
            tally.cell(name, rid, "seeds", r["seeds"], s["seeds"])
            tally.cell(name, rid, "at its threshold", r["score_at_its_threshold"], T1.seeds_then_mean(s["own"]) + s["thresholds"])
            g = T1.seeds_then_mean(s["graders"])
            tally.cell(name, rid, "at the graders' fraction", r["score_at_the_graders_fraction"], g + s["graders_threshold"] + [float(np.mean(s["best"]))], ["v"] * len(g) + ["t"] * n + ["v"])
            tally.cell(name, rid, "marks", r["marks_on_own_pictures_and_on_real"], [float(np.mean(s["marks_own"])), float(np.mean(s["label_own"])), float(np.mean(s["marks_real"])), s["graders_mark"]])
            tally.cell(name, rid, "against the filter", r["against_filter"], [f["val"], pts(np.mean(s["own_val"]) - f["val"]), pts(np.mean(s["graders_val"]) - f["val"]),
                                                                              pts(np.mean(s["own"]) - f["whole"]), pts(np.mean(s["graders"]) - f["whole"])])
            tally.cell(name, rid, "against the null set", r["against_null"], [pts(np.mean(s["own"]) - np.mean(null["own"])), pts(np.mean(s["graders"]) - np.mean(null["graders"]))])
            e = [pts(np.mean(s["own"]) - np.mean(earlier["own"])), pts(np.mean(s["graders"]) - np.mean(earlier["graders"]))]
            if stroke:
                e += [pts(np.mean(s["own"]) - np.mean(stroke["own"])), pts(np.mean(s["graders"]) - np.mean(stroke["graders"]))]
            tally.cell(name, rid, "against the earlier simulator", r["against_earlier_simulator"], e)
        else:
            n = M.of(tag, test)[0]
            d, s = n.doc, n.rec["summary"]
            f = flt[test]
            null, earlier = M.of("nullcurves", test)[0], M.of("kreitner", test)[0]
            b, g = d["best_tried"], d["graders_exact"]
            tally.cell(name, rid, "seeds", r["seeds"], [n.seed])
            tally.cell(name, rid, "at its threshold", r["score_at_its_threshold"], [float(n.own.mean()), n.thr])
            tally.cell(name, rid, "at the graders' fraction", r["score_at_the_graders_fraction"], [g["cl_f1"], g["threshold"], b["cl_f1"], b["threshold"], d["largest_output_on_real"]], ["v", "t", "v", "v", "v"])
            tally.cell(name, rid, "marks", r["marks_on_own_pictures_and_on_real"], [d["own"]["val"]["marks"], d["own"]["val"]["label"], s["pred_fraction"]["mean"], s["zone_pred_fraction"]["mean"],
                                                                                    n.label_fraction, d["own_share_of_marks_in_zone_colleagues_formula"], s["zone_fraction"]["mean"]])
            tally.cell(name, rid, "against the filter", r["against_filter"], [f["val"], pts(float(n.own[n.is_val].mean()) - f["val"]), f["whole"], pts(float(n.own.mean()) - f["whole"])])
            tally.cell(name, rid, "against the null set", r["against_null"], [pts(float(n.own.mean() - null.own.mean())), float(null.own.mean()), null.doc["own_share_of_marks_in_zone_colleagues_formula"]])
            tally.cell(name, rid, "against the earlier simulator", r["against_earlier_simulator"], [pts(float(n.own.mean() - earlier.own.mean())), float(earlier.own.mean())])
    text = (L.T / "results.md").read_text()
    in_report = {"answers_found_in_results_md": sum(1 for q in c["questions"] if q["answer"] in text), "sizes_found_in_results_md": sum(1 for q in c["questions"] if q["size_and_spread"] in text),
                 "verdict_found_in_results_md": all(part.strip() in text for part in c["verdict"].split(" (") if len(part) > 60), "questions": len(c["questions"]),
                 "carried": [q["carried_by_the_evidence"] for q in c["questions"]], "rows": len(c["table"]), "not_run_items": len(c["not_run"])}
    out = {"tables": tally.tables, "differences": tally.diffs, "summary_against_results_md": in_report}
    (L.OUT / "v7_summary.json").write_text(json.dumps(out, indent=1))
    for k, t in tally.tables.items():
        print(f"{k}: cells {t['cells']} (agree {t['cells_agree']}), numbers {t['numbers']}: A {t['A']} B {t['B']} T {t['T']} C {t['C']}")
    for d in tally.diffs:
        print("DIFF", d)
    print(in_report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
