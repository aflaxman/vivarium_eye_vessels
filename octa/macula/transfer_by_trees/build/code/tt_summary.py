"""The numbers of the answer and of the stage's summary, taken from the files by code (nothing is typed).

    EVAL_PY -I -B code/tt_summary.py      -> work/summary.json, and tables for the answer: work/answer_tables.md

Reads tables.json (the trainings), work/pictures.json (the picture row), work/set_statistics.json (the labels),
work/harness_check.json and logs/harness_check_full.log (the harness's checks), the addendum's SHA-256.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402

TEST_NAME = {"octa500_3m": "OCTA-500 3 mm, large vessels", "giarratano": "Giarratano, every visible vessel", "rose1_svc": "ROSE-1 superficial", "rose1_dvc": "ROSE-1 deep"}
SCORE = {"dice": "Dice", "cl_f1": "cl-F1 within 3 px"}
LABEL_OF = {"g1lumen_units_inner": ("large: large vessels cut by lumen (18.2 um) from the truth", "large.fraction"), "g1_units_svc": ("all: grader model's fitted rule (grey of 64 or more)", "all.fraction"),
            "g1s_units_svc": ("thick and thin: grader model's stricter rule", "thick_or_thin_fraction"), "g1_units_dvc": ("thin (deep): grader model's fitted rule; grown by a pixel for training", "thin.grown_fraction")}
NOT_CLEAN = " [validation part not clean for this project's pictures; clean for this comparison]"


def f4(x: float | None, sign: bool = False) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return f"{x:+.4f}" if sign else f"{x:.4f}"


def main() -> None:
    plan, sha = tt_plan.load()
    doc = json.loads(tt_plan.TABLES_JSON.read_text())
    stats = json.loads((tp.WORK / "set_statistics.json").read_text())
    check = json.loads((tp.WORK / "harness_check.json").read_text()) if (tp.WORK / "harness_check.json").exists() else {}
    full = (tp.LOGS / "harness_check_full.log").read_text() if (tp.LOGS / "harness_check_full.log").exists() else ""
    sets = []
    for test in plan["tests"]:
        name = plan["set_of_test"][test]
        label, key = LABEL_OF[name]
        for root in plan["roots"]:
            s = stats[name][root][key]
            passes = bool(check.get(f"{root}/{name}", {}).get("passes")) and f"harness check of {name} as {tp.tag(root, name)}: exit 0" in full
            sets.append({"set": tp.tag(root, name), "variant": {"U": "U", "S": "S", "Bs": "B*"}[root], "test": TEST_NAME[test], "pictures": 96, "label": label,
                         "label_fraction": f"{s['mean']:.4f} (SD between pictures {s['sd']:.4f})", "passes_harness_check": passes})
    rows = []
    for test, b in doc["tests"].items():
        note = NOT_CLEAN if test != "octa500_3m" else ""

        def kind(root: str) -> str:
            r1, r2 = b["roots"][root]["reading_1"], b["roots"][root]["reading_2"]
            return (f"{f4(r1['mean'])} (seeds {' / '.join(f4(v) for v in r1['per_seed'].values())}); threshold from the real training part: {f4(r2['mean'])} "
                    f"({' / '.join(f4(v) for v in r2['per_seed'].values())})")

        def diff(changed: str) -> str:
            p = b["pairs"][changed]
            c1, c2 = p["reading_1"], p["reading_2"]
            if c1["reads"] is None:
                return c1["why"]
            return (f"{f4(c1['mean'], True)} (SD {f4(c1['sd'])}; {' / '.join(f4(x, True) for x in c1['d'])}); threshold from the real training part: {f4(c2['mean'], True)} "
                    f"(SD {f4(c2['sd'])}; {' / '.join(f4(x, True) for x in c2['d'])}); floor {b['floor']:g}: {p['reads']}")

        ref = b.get("reference") or {}
        r1 = (ref.get("reading_1") or {}).get("per_seed") or {}
        r2 = (ref.get("reading_2") or {}).get("per_seed") or {}
        known = ref.get("known_before_reading_1") or []
        ref_text = (f"{ref.get('tag')} (eyes 6301 to 6324, engine's trees): " + " / ".join(f4(v) for v in (r1.values() if any(v is not None for v in r1.values()) else known))
                    + ("; threshold from the real training part: " + " / ".join(f4(v) for v in r2.values()) if any(v is not None for v in r2.values()) else "")
                    + (f"; U minus it {f4(ref.get('U_minus_reference_reading_1'), True)}: {'near' if ref.get('near') else 'NOT near'}" if "near" in ref else ""))
        rows.append({"test": TEST_NAME[test] + note, "score": f"{b['score']}, validation part, mean of three training seeds", "U": kind("U"), "S": kind("S"), "Bs": kind("Bs"),
                     "S_minus_U": diff("S"), "Bs_minus_U": diff("Bs"), "reads": b["reads"] or "nothing", "existing_set_for_reference": ref_text})
    pictures = []
    pic = doc.get("pictures") or (json.loads((tp.WORK / "pictures.json").read_text()) if (tp.WORK / "pictures.json").exists() else None)
    if pic:
        for row in pic["rows"]:
            pictures.append({"quantity": row["quantity"], "real": row["real"], "U": row["U"], "S": row["S"] + (f"; S minus U eye by eye {row['S_minus_U']}" if "S_minus_U" in row else ""),
                             "Bs": row["Bs"] + (f"; B* minus U eye by eye {row['Bs_minus_U']}" if "Bs_minus_U" in row else "")})
    out = {"addendum_sha256": sha, "sets": sets, "rows": rows, "pictures_measured": pictures, "records": doc["records"], "reference_records": doc["reference_records"],
           "versions_of_the_code_among_the_records": doc["versions_of_the_code_among_the_records"]}
    (tp.WORK / "summary.json").write_text(json.dumps(out, indent=1))
    lines = ["| set (tag) | trees | test | pictures | label | label fraction (mean over the 96 pictures) | passes the harness's checks |", "|---|---|---|---|---|---|---|"]
    for s in sets:
        lines.append(f"| `{s['set']}` | {s['variant']} | {s['test']} | {s['pictures']} | {s['label']} | {s['label_fraction']} | {'yes' if s['passes_harness_check'] else 'NO'} |")
    (tp.WORK / "answer_tables.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(out, indent=1)[:3000])


if __name__ == "__main__":
    main()
