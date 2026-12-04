"""A description beside the rule, written after the tables were seen (09:35): where the differences sit.

    python3 -I -B code/tt_describe.py        -> work/describe.json, work/describe.md

No reading is made of it. From the 36 records and the 7 reference readings (numbers only): per test and kind of
trees, in reading 1, the secondary scores that the harness writes beside its primary score; per validation image and
seed the difference of the primary score (changed trees minus U); and how often it is above zero.
"""
from __future__ import annotations

import json
from pathlib import Path

T = Path(__file__).resolve().parent.parent
ROOTS = ("U", "S", "Bs")
NAME = {"U": "U", "S": "S", "Bs": "B\\*"}
SETS = {"octa500_3m": "g1lumen_units_inner", "giarratano": "g1_units_svc", "rose1_svc": "g1s_units_svc", "rose1_dvc": "g1_units_dvc"}
SECOND = {"rose1_dvc": ["cl_f1", "cl_precision", "cl_recall", "zone_cl_f1", "zone_cl_precision", "pred_fraction"], "octa500_3m": ["dice", "pred_fraction"],
          "giarratano": ["dice", "pred_fraction"], "rose1_svc": ["dice", "pred_fraction"]}


def rec(root: str, test: str, seed: int) -> dict:
    return json.loads((T / "runs" / f"tbt__tbt_{root}_{SETS[test]}__{test}__unet__s{seed}.json").read_text())


def main() -> None:
    doc: dict = {"note": "a description, no reading; reading 1 unless said", "tests": {}}
    out = []
    for test in SETS:
        r0 = rec("U", test, 0)
        key = r0["primary"]
        block: dict = {"primary": key, "roots": {}, "per_image": {}}
        keys = [k for k in SECOND[test] if k in r0["summary"]]
        out += [f"#### {test}: the harness's other scores of the same networks, reading 1 (mean over the validation images; seed 0 / seed 1 / seed 2)", "",
                "| trees | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
        for root in ROOTS:
            rs = [rec(root, test, s) for s in (0, 1, 2)]
            block["roots"][root] = {k: [r["summary"][k]["mean"] for r in rs] for k in keys}
            out.append(f"| {NAME[root]} | " + " | ".join(" / ".join(f"{r['summary'][k]['mean']:.4f}" for r in rs) for k in keys) + " |")
        out.append("")
        for changed in ("S", "Bs"):
            for reading in (1, 2):
                cells, up, n = [], 0, 0
                for seed in (0, 1, 2):
                    a, b = rec(changed, test, seed), rec("U", test, seed)
                    ra = a["per_image"] if reading == 1 else a["reading_2"]["per_image"]
                    rb = b["per_image"] if reading == 1 else b["reading_2"]["per_image"]
                    assert [x["sid"] for x in ra] == [x["sid"] for x in rb]
                    d = [x[key] - y[key] for x, y in zip(ra, rb)]
                    up += sum(v > 0 for v in d)
                    n += len(d)
                    cells.append(d)
                block["per_image"][f"{changed}_minus_U_reading_{reading}"] = {"per_seed": cells, "above_zero": up, "of": n}
        b = block["per_image"]
        out.append(f"Image by image and seed by seed, {key} of the changed trees minus U: above zero in "
                   f"{b['S_minus_U_reading_1']['above_zero']} of {b['S_minus_U_reading_1']['of']} (S, reading 1), {b['S_minus_U_reading_2']['above_zero']} of {b['S_minus_U_reading_2']['of']} (S, reading 2), "
                   f"{b['Bs_minus_U_reading_1']['above_zero']} of {b['Bs_minus_U_reading_1']['of']} (B\\*, reading 1), {b['Bs_minus_U_reading_2']['above_zero']} of {b['Bs_minus_U_reading_2']['of']} (B\\*, reading 2).")
        out.append("")
        doc["tests"][test] = block
    (T / "work" / "describe.json").write_text(json.dumps(doc, indent=1))
    (T / "work" / "describe.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
