"""answer.md from answer_src.md: the sentences are written by hand in answer_src.md, the tables are put in by code.

    /opt/vev/bin/python -I -B code/tt_build_answer.py

Markers in answer_src.md, each on a line of its own:
    {{TABLES}}        tables.md without its first heading (written by tt_tables.py from the records)
    {{SETS}}          work/answer_tables.md (the twelve sets; tt_summary.py)
    {{LABELS}}        the label statistics of the sets beside the copied sets (work/set_statistics.json)
    {{SAME}}          the checks of work/same_but_for_trees.json, one line each
    {{TREES}}         the drawn vessels of the node tables in the 3 mm field (work/digests)
    {{DESCRIBE}}      work/describe.md (code/tt_describe.py; a description beside the rule, no reading)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402

ROWS = [
    ("g1lumen_units_inner", "large: marked fraction", "large.fraction", 4), ("g1lumen_units_inner", "large: skeleton, mm/mm2", "large.skeleton_mm_per_mm2", 2),
    ("g1lumen_units_inner", "large: stroke (area over skeleton), px", "large.width_px", 2),
    ("g1_units_svc", "all: marked fraction", "all.fraction", 3), ("g1_units_svc", "all: skeleton, mm/mm2", "all.skeleton_mm_per_mm2", 2),
    ("g1s_units_svc", "thick: marked fraction", "thick.fraction", 3), ("g1s_units_svc", "thin: lines, mm/mm2", "thin.length_mm_per_mm2", 2),
    ("g1s_units_svc", "thick or thin (what is trained): marked fraction", "thick_or_thin_fraction", 3),
    ("g1_units_dvc", "thin: lines, mm/mm2", "thin.length_mm_per_mm2", 2), ("g1_units_dvc", "thin grown by a pixel (what is trained): marked fraction", "thin.grown_fraction", 3),
]


def labels() -> str:
    stats = json.loads((tp.WORK / "set_statistics.json").read_text())
    copied = "copied set (eyes 6301 to 6324)"
    out = ["| recipe | quantity (mean over the 96 pictures; SD between pictures) | U | S | B\\* | the copied set (eyes 6301 to 6324) |", "|---|---|---|---|---|---|"]
    for name, title, key, digits in ROWS:
        def cell(root: str) -> str:
            v = stats[name].get(root, {}).get(key)
            return "-" if v is None else f"{v['mean']:.{digits}f} ({v['sd']:.{digits}f})"

        out.append(f"| `{name}` | {title} | {cell('U')} | {cell('S')} | {cell('Bs')} | {cell(copied)} |")
    lumen = stats.get("lumen_label_per_eye", {})
    if lumen:
        def eye(root: str, key: str, digits: int) -> str:
            v = lumen.get(root, {}).get(key)
            return "-" if v is None else f"{v['mean']:.{digits}f} ({v['sd']:.{digits}f})"

        out.append(f"| `g1lumen_units_inner` | per eye: true length of vessel of 18.2 um and more in the label, mm/mm2 (SD between the 24 eyes) | {eye('U', 'mm_per_mm2', 2)} | {eye('S', 'mm_per_mm2', 2)} | {eye('Bs', 'mm_per_mm2', 2)} | - |")
        out.append(f"| `g1lumen_units_inner` | per eye: mean stroke, px | {eye('U', 'stroke_px_mean', 2)} | {eye('S', 'stroke_px_mean', 2)} | {eye('Bs', 'stroke_px_mean', 2)} | - |")
        out.append(f"| `g1lumen_units_inner` | per eye: capillary pieces of 18.2 um and more in the label | {eye('U', 'capillary_pieces', 1)} | {eye('S', 'capillary_pieces', 1)} | {eye('Bs', 'capillary_pieces', 1)} | - |")
    return "\n".join(out)


def trees() -> str:
    """The drawn vessels of the node tables in the 3 mm field, per kind of trees: means over the 24 eyes (work/digests)."""
    keys = [("drawn length in the field, mm/mm2", "mm_per_mm2_in_field", 2), ("of it with a lumen of 9 um and more", "mm_per_mm2_in_field_lumen_9um_or_more", 2),
            ("15 um and more", "mm_per_mm2_in_field_lumen_15um_or_more", 2), ("18.2 um and more (the cut of the large-vessel label)", "mm_per_mm2_in_field_lumen_18.2um_or_more", 2),
            ("30 um and more", "mm_per_mm2_in_field_lumen_30um_or_more", 2), ("widest lumen within 0.6 mm of the fovea, um", "widest_lumen_within_0.6mm_um", 1), ("rows of the node table of the whole eye", "rows", 0)]
    got = {root: [json.loads((tp.WORK / "digests" / f"{seed}__{root}.json").read_text())["trees"] for seed in tp.SEEDS] for root in tp.ROOTS}
    out = ["| node table, 3 x 3 mm at the fovea (mean of the 24 eyes; SD between eyes) | U | S | B\\* | S minus U, eye by eye | B\\* minus U, eye by eye |", "|---|---|---|---|---|---|"]
    for title, key, digits in keys:
        cells, values = [], {}
        for root in tp.ROOTS:
            v = [t[key] for t in got[root] if t.get(key) is not None]
            values[root] = [t.get(key) for t in got[root]]
            m = sum(v) / len(v)
            s = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5
            cells.append(f"{m:.{digits}f} ({s:.{digits}f})")
        for root in ("S", "Bs"):
            d = [a - b for a, b in zip(values[root], values["U"]) if a is not None and b is not None]
            m = sum(d) / len(d)
            s = (sum((x - m) ** 2 for x in d) / (len(d) - 1)) ** 0.5
            cells.append(f"{m:+.{digits}f} ({s:.{digits}f}); lower in {sum(x < 0 for x in d)} of {len(d)} eyes")
        out.append(f"| {title} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def recap() -> str:
    """The eight pairs in one table, from tables.json: the two readings of each pair, its word and why."""
    doc = json.loads((tp.HOME / "tables.json").read_text())
    short = {"octa500_3m": "OCTA-500 3 mm, large vessels (Dice)", "giarratano": "Giarratano (Dice)", "rose1_svc": "ROSE-1 superficial (Dice)", "rose1_dvc": "ROSE-1 deep (cl-F1 within 3 px)"}

    def why(c: dict) -> str:
        if c["reads"] in ("better", "worse"):
            return c["reads"]
        fails = [text for ok, text in ((c["one_sign"], "two signs"), (c["mean_above_spread"], "mean not above the spread"), (c["not_under_floor"], "under the floor")) if not ok]
        return "nothing (" + ", ".join(fails) + ")"

    def cell(p: dict) -> str:
        c1, c2 = p["reading_1"], p["reading_2"]
        word = f"**{p['reads']}**"
        return (f"{c1['mean']:+.4f} (SD {c1['sd']:.4f}): {why(c1)}; reading 2: {c2['mean']:+.4f} (SD {c2['sd']:.4f}): {why(c2)} | {word}")

    out = ["| test | floor | S minus U: reading 1; reading 2 | S reads | B\\* minus U: reading 1; reading 2 | B\\* reads | the test's word |", "|---|---|---|---|---|---|---|"]
    for test, b in doc["tests"].items():
        out.append(f"| {short[test]} | {b['floor']:g} | {cell(b['pairs']['S'])} | {cell(b['pairs']['Bs'])} | {b['reads']} |")
    return "\n".join(out)


def same() -> str:
    doc = json.loads((tp.WORK / "same_but_for_trees.json").read_text())
    return "\n".join(f"- {'holds' if c['holds'] else 'DOES NOT HOLD'}: {c['check']}" + (f" ({c['detail']})" if c["detail"] else "") for c in doc["checks"])


def main() -> None:
    src = (tp.HOME / "answer_src.md").read_text()
    tables = (tp.HOME / "tables.md").read_text().split("\n", 1)[1].lstrip("\n")
    tables = tables.replace("\n## ", "\n### ").replace("\n### Reading", "\n#### Reading")  # one level down, under the answer's own heading
    describe = tp.WORK / "describe.md"  # code/tt_describe.py: a description beside the rule, written after the tables were seen
    fill = {"{{TABLES}}": tables, "{{SETS}}": (tp.WORK / "answer_tables.md").read_text().rstrip("\n"), "{{LABELS}}": labels(), "{{SAME}}": same(), "{{TREES}}": trees(),
            "{{DESCRIBE}}": describe.read_text().rstrip("\n") if describe.exists() else "", "{{RECAP}}": recap(),
            "{{FOLDER-MB}}": subprocess.run(["du", "-sm", str(tp.HOME)], capture_output=True, text=True, check=True).stdout.split()[0]}
    for marker, text in fill.items():
        assert src.count(marker) <= 1, marker
        src = src.replace(marker, text)
    assert "{{" not in src, "a marker of answer_src.md was not filled"
    (tp.HOME / "answer.md").write_text(src)
    print("answer.md written:", len(src), "characters")


if __name__ == "__main__":
    main()
