"""The small fields for the report: the seven at the places where the drainage of the reference bed
looks the farthest, the twelve on an even grid."""
import json

import fields_of as f

WORST = [(-7.048, -1.429), (-8.515, 0.454), (-5.848, 1.227), (-7.552, 1.439), (-5.555, 0.17), (-5.071, 1.655), (-6.494, 0.857)]
EVEN = [(x, y) for y in (-1.6, 0.0, 1.6) for x in (-8.6, -7.6, -6.6, -5.6)]
for tag, places in (("placed where a square needed the most", WORST), ("on an even grid", EVEN)):
    rows = [json.load(open(f"{f.OUT}/small_12_{x:g}_{y:g}.json")) for x, y in places]
    print(tag, len(rows), "fields,", sum(r["pieces"][0] for r in rows), "pieces,", sum(sum(r["alone"]) for r in rows), "alone,",
          sum(r["lumens"] > 0 for r in rows), "fields with another lumen,", sum(r["lumens"] for r in rows), "such pieces")
    for r in rows:
        if r["lumens"]:
            print("   ", r["centre"], r["pieces"][0], r["lumens"], f"{100 * r['by']:.2g} %", f"{r['deepest']:.3f} mm")
