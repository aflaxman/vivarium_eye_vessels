"""Every number of rules_answer.md in one place, read from the files under out/ (nothing is computed here).

    /opt/vev/bin/python -I -B answer_numbers.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g


def load(name):
    path = g.OUT / name
    return json.loads(path.read_text()) if path.exists() else None


def f(x, n=3):
    return "nan" if x is None else f"{x:.{n}f}"


rules = load("rules.json")
print("PARAMETERS", json.dumps(rules["parameters"]))
for part in ("train", "val"):
    doc = load(f"rules_{part}.json")
    if not doc:
        print(part, "not read yet")
        continue
    print(f"\n== {part} ==")
    a = doc["all"]
    gm = a["graders"]
    print(f"all graders: F {f(gm['F'])} L {f(gm['L'], 1)} width {f(gm['width_px'], 2)} shares {f(gm['share_1_to_2_px'], 2)}/{f(gm['share_3_to_4_px'], 2)}/{f(gm['share_5_px_or_more'], 3)}; pictures {a['pictures']}")
    for reading in ("nothing_removed", "label_as_truth"):
        r = a[reading]
        print(f"all {reading}: found {f(r['found'])} precision {f(r['precision'])} Dice {f(r['dice'])} F {f(r['F'])} L {f(r['L'], 1)} width {f(r['width_px'], 2)} shares {f(r['share_1_to_2_px'], 2)}/{f(r['share_3_to_4_px'], 2)}/{f(r['share_5_px_or_more'], 3)} "
              f"cost {f(r['cost'])}" + (f" removed {f(r['removed_share'])}" if "removed_share" in r else ""))
    s = doc["svc"]
    gm = s["graders"]["thick"]
    print(f"thick graders: F {f(gm['F'], 4)} L {f(gm['L'], 2)} width {f(gm['width_px'], 2)} shares {f(gm['share_1_to_2_px'], 2)}/{f(gm['share_3_to_4_px'], 2)}/{f(gm['share_5_px_or_more'], 3)}; pictures {s['pictures']}")
    gt = s["graders"]["thin"]
    print(f"thin graders: L {f(gt['L'], 2)} on thick {f(gt['on_thick'])}")
    for reading in ("nothing_removed", "label_as_truth"):
        r = s[reading]["thick"]
        print(f"thick {reading}: found {f(r['found'])} precision {f(r['precision'])} Dice {f(r['dice'])} F {f(r['F'], 4)} L {f(r['L'], 2)} width {f(r['width_px'], 2)} shares {f(r['share_1_to_2_px'], 2)}/{f(r['share_3_to_4_px'], 2)}/{f(r['share_5_px_or_more'], 3)} cost {f(r['cost'])}")
        r = s[reading]["thin"]
        print(f"thin {reading}: found {f(r['found'])} precision {f(r['precision'])} cl-F1@3 {f(r['cl_f1_at_3'])} L {f(r['L'], 2)} on thick {f(r['on_thick'])} cost {f(r['cost'])}")
        r = s[reading]["thick_or_thin"]
        print(f"thick or thin {reading}: Dice {f(r['dice'])} F {f(r['F'], 4)} graders F {f(r.get('F_graders'), 4)}")
    d = doc["deep"]
    gm = d["graders"]
    print(f"deep graders: L {f(gm['L'])} grown F {f(gm['grown_F'], 4)}; zone found {f(d['zone_found'], 2)}; pictures {d['pictures']}")
    for reading in ("nothing_removed", "label_as_truth"):
        r = d[reading]
        print(f"deep {reading}: found {f(r['found'])} precision {f(r['precision'])} cl-F1@3 {f(r['cl_f1_at_3'])} L {f(r['L'])} grown F {f(r['grown_F'], 4)} cost {f(r['cost'])}")
for part in ("train", "val"):
    doc = load(f"large2_{part}.json")
    if not doc:
        print("large", part, "not read yet")
        continue
    gm = doc["graders"]
    print(f"\nlarge {part}: {doc['pictures']} pictures; graders F {f(gm['F'], 4)} L {f(gm['L'], 2)} width {f(gm['width_px'], 2)} shares {f(gm['share_1_to_2_px'], 2)}/{f(gm['share_3_to_4_px'], 2)}/{f(gm['share_5_px_or_more'], 3)}")
    for reading in ("nothing_removed", "as_the_set_maker_ran_it_without_the_border", "label_as_truth"):
        r = doc[reading]
        print(f"large {reading}: found {f(r['found'])} precision {f(r['precision'])} Dice {f(r['dice'])} F {f(r['F'], 4)} L {f(r['L'], 2)} width {f(r['width_px'], 2)} shares {f(r['share_1_to_2_px'], 2)}/{f(r['share_3_to_4_px'], 2)}/{f(r['share_5_px_or_more'], 3)} cost {f(r['cost'])}"
              + (f" removed pieces {f(r['removed_pieces_share'])}" if "removed_pieces_share" in r else ""))
for name in ("line_ends.json", "line_offsets.json"):
    doc = load(name)
    print("\n" + name, json.dumps(doc) if doc else "not there")
tests = load("tests.json")
print("\ntests:", tests["passed"], "passed,", tests["failed"], "failed" if tests else "")
for name in ("harness_check.json", "check_sets.json"):
    doc = load(name)
    if doc:
        print(name, {k: (v.get("passes") if "passes" in v else v.get("fault_count")) for k, v in doc.items()})
