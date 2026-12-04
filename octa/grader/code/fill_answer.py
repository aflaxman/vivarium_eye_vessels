"""The tables of rules_answer.md that are made from the files under out/ (sections 6, 7 and 8), written in place of
their placeholders. The prose of the answer is written by hand; no number in these tables is typed.

    /opt/vev/bin/python -I -B fill_answer.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402

ANSWER = g.HOME / "rules_answer.md"


def load(name: str) -> dict:
    return json.loads((g.OUT / name).read_text())


def pixel_row(label: str, part: str, graders: dict, rule: dict, pictures: int) -> str:
    def shares(m):
        return f"{m['share_1_to_2_px']:.2f} / {m['share_3_to_4_px']:.2f} / {m['share_5_px_or_more']:.2f}"

    return (f"| {label} | {part} ({pictures}) | {rule['found']:.3f} | {rule['precision']:.3f} | {rule['dice']:.3f} | {rule['F']:.3f} ({graders['F']:.3f}) | {rule['L']:.2f} ({graders['L']:.2f}) | "
            f"{shares(rule)} ({shares(graders)}) | {rule['cost']:.3f} |")


def line_row(label: str, part: str, graders: dict, rule: dict, pictures: int, extra: str = "") -> str:
    return f"| {label} | {part} ({pictures}) | {rule['found']:.3f} | {rule['precision']:.3f} | {rule['cl_f1_at_3']:.3f} | {rule['L']:.2f} ({graders['L']:.2f}) | {extra} | {rule['cost']:.3f} |"


def tables() -> tuple[str, str]:
    train, val = load("rules_train.json"), load("rules_val.json")
    large = {"training": load("large2_train.json"), "validation": load("large2_val.json")}
    parts = (("training", train), ("validation", val))
    a = ["Each rule with its fitted numbers, applied to the real pictures; nothing removed (reading (a) of the cost). In brackets: the graders' own label. "
         "`found`: share of the graders' label that the rule marks (lines: within 2 px); `right`: share of the rule's marks that lie on the graders' label (lines: within 2 px). "
         "The validation parts (Giarratano 22 to 30, ROSE-1 26 to 30, OCTA-500 10441 to 10450) were read once, with these numbers; nothing was fitted on them.", "",
         "| pixel label | part (pictures) | found | right | Dice | marked fraction | skeleton, mm/mm2 | skeleton 1-2 / 3-4 / 5+ px wide | cost |", "|---|---|---|---|---|---|---|---|---|"]
    for name, doc in parts:
        a.append(pixel_row("all", name, doc["all"]["graders"], doc["all"]["nothing_removed"], doc["all"]["pictures"]))
    for name, doc in parts:
        a.append(pixel_row("thick", name, doc["svc"]["graders"]["thick"], doc["svc"]["nothing_removed"]["thick"], doc["svc"]["pictures"]))
    for name, doc in large.items():
        a.append(pixel_row("large (large2, taken over)", name + (", every fourth eye" if name == "training" else ""), doc["graders"], doc["nothing_removed"], doc["pictures"]))
    a += ["", "| line label | part (pictures) | found | right | cl-F1 at 3 px | lines, mm/mm2 | other | cost |", "|---|---|---|---|---|---|---|---|"]
    for name, doc in parts:
        r, gm = doc["svc"]["nothing_removed"]["thin"], doc["svc"]["graders"]["thin"]
        a.append(line_row("thin (superficial)", name, gm, r, doc["svc"]["pictures"], f"share of line pixels on thick {r['on_thick']:.3f} ({gm['on_thick']:.3f})"))
    for name, doc in parts:
        r, gm = doc["deep"]["nothing_removed"], doc["deep"]["graders"]
        a.append(line_row("thin (deep)", name, gm, r, doc["deep"]["pictures"], f"grown by a pixel: fraction {r['grown_F']:.4f} ({gm['grown_F']:.4f}); zone found in {doc['deep']['zone_found']:.2f} of the pictures"))
    a += ["", "The union that the harness trains on for ROSE-1 superficial (thick or thin): "
          + "; ".join(f"{name} Dice {doc['svc']['nothing_removed']['thick_or_thin']['dice']:.3f}, marked fraction {doc['svc']['nothing_removed']['thick_or_thin']['F']:.3f} (graders {doc['svc']['nothing_removed']['thick_or_thin']['F_graders']:.3f})"
                      for name, doc in parts) + ".",
          "large2 as the set maker ran it, without the mirrored border, on the same eyes: "
          + "; ".join(f"{name} Dice {doc['as_the_set_maker_ran_it_without_the_border']['dice']:.3f}, marked fraction {doc['as_the_set_maker_ran_it_without_the_border']['F']:.4f}" for name, doc in large.items()) + "."]

    b = ["On the real pictures the graders' label stands in for the truth: a mark of the rule that lies on no labelled vessel is taken away, exactly as the truth of a simulated picture takes marks away "
         "(pixels of `all`: no label pixel within 2 px; centre lines of thick: not within a pixel of the thick label; lines: no graders' line within 2 px; pieces of large: less than half on the label grown by a pixel). "
         "What is left is the closest that a label made by this rule can come to the graders' own on that picture.", "",
         "| label | part | found | right | Dice or cl-F1 at 3 px | marked fraction or mm/mm2 (graders) |", "|---|---|---|---|---|---|"]
    for name, doc in parts:
        r, gm = doc["all"]["label_as_truth"], doc["all"]["graders"]
        b.append(f"| all | {name} | {r['found']:.3f} | {r['precision']:.3f} | Dice {r['dice']:.3f} | {r['F']:.3f} ({gm['F']:.3f}); the label took {r['removed_share']:.3f} of the marks away |")
    for name, doc in parts:
        r, gm = doc["svc"]["label_as_truth"]["thick"], doc["svc"]["graders"]["thick"]
        b.append(f"| thick | {name} | {r['found']:.3f} | {r['precision']:.3f} | Dice {r['dice']:.3f} | {r['F']:.3f} ({gm['F']:.3f}) |")
    for name, doc in parts:
        r, gm = doc["svc"]["label_as_truth"]["thin"], doc["svc"]["graders"]["thin"]
        b.append(f"| thin (superficial) | {name} | {r['found']:.3f} | {r['precision']:.3f} | cl-F1 {r['cl_f1_at_3']:.3f} | {r['L']:.2f} ({gm['L']:.2f}) mm/mm2 |")
    for name, doc in parts:
        u = doc["svc"]["label_as_truth"]["thick_or_thin"]
        b.append(f"| thick or thin (what the harness scores) | {name} | | | Dice {u['dice']:.3f} | {u['F']:.3f} ({doc['svc']['nothing_removed']['thick_or_thin']['F_graders']:.3f}) |")
    for name, doc in parts:
        r, gm = doc["deep"]["label_as_truth"], doc["deep"]["graders"]
        b.append(f"| thin (deep) | {name} | {r['found']:.3f} | {r['precision']:.3f} | cl-F1 {r['cl_f1_at_3']:.3f} | {r['L']:.2f} ({gm['L']:.2f}) mm/mm2 |")
    for name, doc in large.items():
        r, gm = doc["label_as_truth"], doc["graders"]
        b.append(f"| large | {name} | {r['found']:.3f} | {r['precision']:.3f} | Dice {r['dice']:.3f} | {r['F']:.4f} ({gm['F']:.4f}); {r['removed_pieces_share']:.3f} of the marked pieces taken away |")
    return "\n".join(a), "\n".join(b)


def sets_table() -> str:
    stats = load("set_statistics.json")
    check = load("harness_check.json") if (g.OUT / "harness_check.json").exists() else {}
    own = load("check_sets.json") if (g.OUT / "check_sets.json").exists() else {}
    lines = ["| set | pictures of | labels | harness's check (its own functions, no PyTorch) | my checks: faults | what the truth took away |", "|---|---|---|---|---|---|"]
    for name, entry in stats.items():
        labels = ", ".join(sorted({r["label"] for r in entry["table"] if r["label"] != "thick_or_thin"}))
        removed = ", ".join(f"{k} {v:.3f}" for k, v in entry["share_of_the_rules_marks_that_the_truth_took_away"].items() if k not in ("zone_found", "large_pieces_removed_share"))
        lines.append(f"| `{name}` | `{entry['pictures_from']}` | {labels} | {'passes' if check.get(name, {}).get('passes') else 'NOT CHECKED' if name not in check else 'FAILS'} | "
                     f"{own.get(name, {}).get('fault_count', 'not run')} | {removed} |")
    lines += ["", "Label statistics, means over the 96 pictures of a set (the full table with every quantity and the SD between pictures: `out/set_statistics.md`):", "",
              "| set | label | quantity | real training part | before (round 2 label on the same pictures) | now |", "|---|---|---|---|---|---|"]
    keep = ("marked fraction", "skeleton, mm/mm2", "stroke, px (area over skeleton)", "lines, mm/mm2", "lines off thick, mm/mm2", "share of line pixels on thick", "thick or thin, marked fraction", "lines grown by a pixel, marked fraction",
            "marked fraction, regions beside the fovea (91 px)", "skeleton, mm/mm2, regions beside the fovea (91 px)")
    for name, entry in stats.items():
        for r in entry["table"]:
            if r["quantity"] in keep:
                lines.append(f"| `{name}` | {r['label']} | {r['quantity']} | {r['real']:.3f} | {r['before']:.3f} | {r['now']:.3f} |")
    return "\n".join(lines)


def main() -> None:
    text = ANSWER.read_text()
    a, b = tables()
    for key, value in (("@@TABLE_TRAIN_VAL@@", a), ("@@BOUND@@", b), ("@@SETS@@", sets_table())):
        if key in text:
            text = text.replace(key, value)
        else:
            print("placeholder not found (already filled?):", key)
    ANSWER.write_text(text)
    print("filled; placeholders left:", sorted(set(part.split("@@")[0] for part in text.split("@@")[1::2])))


if __name__ == "__main__":
    main()
