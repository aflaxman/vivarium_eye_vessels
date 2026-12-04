"""Summary of the same-tissue comparisons under work/same (the judge's same_tissue.py wrote them)."""
import json, sys
from pathlib import Path
folder = Path(sys.argv[1]); pattern = sys.argv[2] if len(sys.argv) > 2 else "*.json"
total = dict(comparisons=0, pieces=0, without=0, lumen=0, label=0, bed0_pieces=0, bed0_without=0, bed4_pieces=0, bed4_without=0)
bad = []
for path in sorted(folder.glob(pattern)):
    r = json.loads(path.read_text())
    if "a_in_b" not in r:
        continue
    total["comparisons"] += 1
    for way in ("a_in_b", "b_in_a"):
        w = r[way]
        total["pieces"] += w["pieces"]
        total["without"] += w.get("without_the_same_piece", 0)
        total["lumen"] += w.get("with_another_lumen", 0)
        total["label"] += w.get("with_another_kind_bed_or_role", 0)
        by = w.get("by_bed (pieces that are not drawn)", {})
        total["bed0_pieces"] += by.get("nerve fibre layer", {}).get("pieces", 0)
        total["bed0_without"] += by.get("nerve fibre layer", {}).get("without", 0) + by.get("nerve fibre layer", {}).get("another_lumen", 0)
        total["bed4_pieces"] += by.get("connecting", {}).get("pieces", 0)
        total["bed4_without"] += by.get("connecting", {}).get("without", 0) + by.get("connecting", {}).get("another_lumen", 0)
        if w.get("without_the_same_piece", 0) or w.get("with_another_lumen", 0) or w.get("with_another_kind_bed_or_role", 0):
            bad.append((path.name, way, w.get("without_the_same_piece"), w.get("with_another_lumen"), w.get("with_another_kind_bed_or_role"),
                        {k: (v["without"], v["another_lumen"], v.get("farthest_inside_the_edge_um (a piece without a partner or with another lumen)")) for k, v in by.items() if v["without"] or v["another_lumen"]},
                        "drawn", w.get("drawn_vessels", {}).get("without")))
print(json.dumps(total))
for b in bad:
    print("DIFFERS", b)
