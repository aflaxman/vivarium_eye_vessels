"""The tables of the report, written from part1.json, part2.json, part3.json, part4.json and
out/small_*.json, so that no number is copied by hand."""
import glob
import json
import re

import fields_of as f


def title(name):
    seed, x, y, side = name.split("_")[:4]
    return f"eye {seed}, ({float(x):g}, {float(y):g}), {float(side):g} mm"


def thousands(n):
    return f"{n:,}"


def first():
    done = json.load(open(f.HERE + "/part1.json"))
    print("| Field | Pieces saved, halo 1.5 / 2.0 | Pieces that the other has not | Same piece, two lumens | How deep inside the border of the saved square |")
    print("|---|---|---|---|---|")
    for name, d in done.items():
        n = d["numbers"]
        lumens = "0" if not n["lumens"] else f"{n['lumens']}, by up to {100 * n['by']:.2g} % ({n['um']:.2g} um); {n['over'][2]} by more than 1 %"
        deep = "-" if n["deepest"] is None else f"{n['deepest']:.3f} mm"
        print(f"| {title(name)} | {thousands(d['whole'][0])} / {thousands(d['whole'][1])} | {n['alone'][0]} / {n['alone'][1]} | {lumens} | {deep} |")
    checks = [c for d in done.values() for c in d["checks"]]
    print(len(checks), "networks; taken by validate:", sum(c["validate"] == "taken" for c in checks),
          "; with a blind end, an island, a vessel on no way, of arteries only, veins only, neither:",
          [sum(c["way"][k] > 0 for c in checks) for k in ("blind_ends", "islands", "on_no_way", "arteries_only", "veins_only", "neither")],
          "; the removal left something in what is saved:", sum(c["removal"]["left_saved"]["pieces"] > 0 for c in checks),
          "; a box smaller by 0.3 mm decides otherwise:", sum(c["removal"]["smaller_box"]["pieces"] > 0 for c in checks),
          "; vessels of the field proper", int(min(c["way"]["vessels"] for c in checks)), "to", int(max(c["way"]["vessels"] for c in checks)))


def second():
    done = json.load(open(f.HERE + "/part2.json"))
    print("| Pair | Pieces saved | Both save | Pieces in it | Alone | Two lumens |")
    print("|---|---|---|---|---|---|")
    for name, d in done.items():
        a, b = name.split(" and ")
        seed, x, y, side = a.split("_")[:4]
        _, x2, y2, _ = b.split("_")[:4]
        q, n = d["square"], d["numbers"]
        print(f"| eye {seed}, ({float(x):g}, {float(y):g}) and ({float(x2):g}, {float(y2):g}), {float(side):g} mm | {thousands(d['whole'][0])} and {thousands(d['whole'][1])} | {q[1] - q[0]:.2f} by {q[3] - q[2]:.2f} mm | {thousands(n['pieces'][0])} and {thousands(n['pieces'][1])} | {n['alone'][0]} and {n['alone'][1]} | {n['lumens']} |")


def third():
    done = json.load(open(f.HERE + "/part3.json"))

    def on(x, y):
        return 4.0 < x < 5.0 and abs(y) < 1.0

    groups = (
        ("about the fovea", lambda x, y: (x * x + y * y) ** 0.5 <= 3.0),
        ("on the nerve head", on),
        ("6 mm and more from the fovea", lambda x, y: (x * x + y * y) ** 0.5 >= 5.9 and not on(x, y)),
    )
    widths = (1.0, 1.2, 1.3, 1.5)
    print("| Beds | Square | " + " | ".join(f"{w} mm" for w in widths) + " |")
    print("|---|---|" + "---|" * len(widths))
    of = {k: [n for n in done if holds(*map(float, n.split("_")[1:3]))] for k, holds in groups}
    assert sorted(sum(of.values(), [])) == sorted(done), set(done) ^ set(sum(of.values(), []))
    of["all"] = list(done)
    for group, names in of.items():
        for side in (0.8, 0.4):
            cells = []
            for far in widths:
                rows = [r for n in names for r in done[n]["rows"] if r["side"] == side and r["about"] == far]
                other = [r for r in rows if r["others"]]
                cells.append(f"{len(other)} of {len(rows)}" + (f", {100 * max(r['by'] for r in other):.2g} %; {sum(r['others'] for r in other):,} of {sum(r['pieces'] for r in rows):,} pieces" if other else ""))
            print(f"| {len(names)} {group} | {side} mm | " + " | ".join(cells) + " |")


def fourth():
    done = json.load(open(f.HERE + "/part4.json"))
    print("| Field | Lines, superficial / intermediate / deep | Their lumens before the factors | Factor for what drains | Lattice beyond the box, x0 x1 y0 y1 |")
    print("|---|---|---|---|---|")
    for name, d in done.items():
        beds = [d[k] for k in ("superficial", "intermediate", "deep")]
        lines = " / ".join(f"{b.get('innermost', [0])[0]:.2f}" for b in beds)
        lumens = " / ".join(f"{b.get('lumen >1e-9', [0, 0])[1]:.2f}" for b in beds)
        factor = d["deep, factor for what drains"].get("factor >1e-9", [0, 0])[1]
        print(f"| {title(name)} | {lines} | {lumens} | {factor:.2f} | {' '.join(f'{v:.2f}' for v in d['lattice beyond the box'])} |")


def small():
    rows = [json.load(open(p)) for p in glob.glob(f"{f.OUT}/small_*.json")]
    print(len(rows), "small fields;", sum(r["pieces"][0] != r["pieces"][1] for r in rows), "with other numbers of pieces;",
          sum(sum(r["alone"]) > 0 for r in rows), "with a piece alone;", sum(r["lumens"] > 0 for r in rows), "with a lumen that differs;",
          sum(r["pieces"][0] for r in rows), "pieces;", min(r["pieces"][0] for r in rows), "to", max(r["pieces"][0] for r in rows))
    for r in sorted(rows, key=lambda r: -r["by"]):
        if r["lumens"] or sum(r["alone"]):
            print("  ", r["centre"], r["pieces"], "alone", r["alone"], "lumens", r["lumens"], f"by {100 * r['by']:.2g} %, {r['deepest']:.3f} mm inside")


if __name__ == "__main__":
    for part in (first, second, third, fourth, small):
        print()
        part()
