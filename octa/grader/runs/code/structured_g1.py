"""out/structured.json: the table of the answer in the shape the coordinator's form asks for, from out/results.json.

    python -I structured_g1.py

One row per trained set and test (the sets of this stage, then the bar), every number a string taken from
results.json: nothing is typed. Also the list of the jobs that have no record.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"
BAR = {"nullcurves": "NULL SET (random curves, no anatomy)", "kreitner": "earlier simulator (Kreitner et al. 2024)", "kreitnerstroke": "earlier simulator's pictures with stroke labels"}
TEST = {"giarratano": "Giarratano (Dice)", "rose1_svc": "ROSE-1 superficial (Dice)", "rose1_dvc": "ROSE-1 deep (cl-F1 at 3 px)", "octa500_3m": "OCTA-500 3 mm (Dice)"}


def per_seed(v) -> str:
    v = [x for x in (v or []) if x is not None]
    if not v:
        return "not read"
    if len(v) == 1:
        return f"{v[0]:.3f}"
    return " / ".join(f"{x:.3f}" for x in v) + f" (mean {float(np.mean(v)):.3f})"


def mean(v) -> str:
    v = [x for x in (v or []) if x is not None]
    return "-" if not v else f"{float(np.mean(v)):.3f}"


def main() -> None:
    doc = json.loads((OUT / "results.json").read_text())
    rows = []
    for test, t in doc["tests"].items():
        flt = t["filter"]
        filt = "-" if not flt else f"{flt['whole']:.3f} on the whole development part (optimistic) / {flt['validation_part']:.3f} on the validation part"
        old_of = dict(t["old_of"])
        old_tags = dict(t["old_of"])
        for tag in t["order"] + [b for b in BAR if t["bar"].get(b)]:
            r = t["sets"].get(tag) if tag not in BAR else t["bar"][tag]
            if r is None:
                continue
            words = BAR[tag] if tag in BAR else f"{tag} ({t['words_of_set'][tag]})"
            thr = " / ".join(f"{x:g}" + (" END OF GRID" if e else "") for x, e in zip(r["thresholds"], r["threshold_at_an_end_of_the_grid"]))
            old_tag = old_of.get(tag)
            old = t["sets"].get(old_tag) if old_tag else None
            if old:
                p = t["new_minus_old"][tag]
                diff = f"; new minus old {100 * p['own']['mean']:+.1f} points at their own thresholds"
                if p.get("graders"):
                    diff += f", {100 * p['graders']['mean']:+.1f} at the graders' fraction"
                diff += f" ({p['carried']})"
                same = (f"{old_tag}: {mean(old['own'])} at its own threshold, {mean(old.get('graders'))} at the graders' fraction, "
                        f"{mean(old['own_validation_part'])} / {mean(old.get('graders_validation_part'))} on the validation part{diff}")
            elif old_tag:
                same = f"{old_tag}: not run yet"
            elif tag in set(old_tags.values()):
                same = "this row IS the label before, on the same pictures as " + ", ".join(k for k, v in old_tags.items() if v == tag)
            else:
                same = "-" if tag in BAR else "no row with the same pictures and another label (other pictures: see the set's name)"
            rows.append({"test": TEST[test], "set": words, "seeds": ", ".join(str(s) for s in r["seeds"]),
                         "own_threshold": f"{per_seed(r['own'])}; threshold {thr}; marks {mean(r['marks_real'])} of a real picture (graders {r['graders_mark']:.3f})",
                         "at_graders_fraction": per_seed(r.get("graders")),
                         "validation_part": f"own threshold {per_seed(r['own_validation_part'])}; graders' fraction {per_seed(r.get('graders_validation_part'))}",
                         "same_pictures_old_label": same, "best_filter": filt})
    out = {"written": doc["written"], "table": rows, "missing_jobs": doc["queue"]["missing"], "with_a_record": doc["queue"]["with_a_record"], "planned": doc["queue"]["planned"]}
    (OUT / "structured.json").write_text(json.dumps(out, indent=1))
    print(f"structured.json: {len(rows)} rows, {len(out['missing_jobs'])} jobs without a record")


if __name__ == "__main__":
    main()
