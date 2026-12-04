"""Summary of the builds with another halo against the default build (judge B's same_tissue.py wrote the comparisons under
work/reach): for each, by bed, the pieces of what is saved without the same piece or with another lumen, and how far inside
the saved edge the farthest of them lies. The reach from the edge of the built box is the halo of the smaller build plus that.
    python jm_reach_summary.py [FOLDER] -> work/reach_summary.json"""
import json, re, sys
from pathlib import Path
W = Path(__file__).resolve().parent.parent / "work"
folder = Path(sys.argv[1]) if len(sys.argv) > 1 else W / "reach"
out = {}
for path in sorted(folder.glob("*_saved.json")):
    r = json.loads(path.read_text())
    halo = float(re.search(r"halo([0-9.]+)_vs", path.name).group(1))
    row = {"halo": halo, "pieces": r["a_in_b"]["pieces"], "by_bed": {}, "field": r["a"]["field"]}
    worst = None
    for way in ("a_in_b", "b_in_a"):
        w = r[way]
        for bed, v in w.get("by_bed (pieces that are not drawn)", {}).items():
            far = v.get("farthest_inside_the_edge_um (a piece without a partner or with another lumen)")
            cell = row["by_bed"].setdefault(bed, {"without": 0, "another_lumen": 0, "farthest_inside_um": None})
            cell["without"] += v["without"]; cell["another_lumen"] += v["another_lumen"]
            if far is not None:
                cell["farthest_inside_um"] = far if cell["farthest_inside_um"] is None else max(cell["farthest_inside_um"], far)
                worst = far if worst is None else max(worst, far)
        row.setdefault("drawn_without", 0); row["drawn_without"] += w.get("drawn_vessels", {}).get("without", 0)
        row.setdefault("labels", 0); row["labels"] += w.get("with_another_kind_bed_or_role", 0)
    small = min(halo, 1.0)
    row["farthest_difference_inside_the_saved_edge_um"] = worst
    row["reach_from_the_edge_of_the_smaller_built_box_mm"] = None if worst is None else round(small + worst / 1000.0, 3)
    row["in_the_field_proper"] = bool(worst is not None and worst > 400.0)
    out[path.stem] = row
(W / "reach_summary.json").write_text(json.dumps(out, indent=1) + "\n")
for name, row in out.items():
    cells = {k: (v["without"], v["another_lumen"], None if v["farthest_inside_um"] is None else round(v["farthest_inside_um"])) for k, v in row["by_bed"].items() if v["without"] or v["another_lumen"]}
    print(f"{name:42s} pieces {row['pieces']:7d} | by bed (without, lumen, farthest um inside the saved edge): {cells} | drawn {row['drawn_without']} labels {row['labels']} | reach {row['reach_from_the_edge_of_the_smaller_built_box_mm']} mm" + (" | IN THE FIELD PROPER" if row["in_the_field_proper"] else ""))
