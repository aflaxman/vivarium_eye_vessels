"""Print the parts of the descriptions that say what the labels mean."""
import json
import sys
from pathlib import Path

import pandas as pd

import interchange as ix
from paths import NETWORKS

name = sys.argv[1] if len(sys.argv) > 1 else "fovea3_2001"
for design, table in NETWORKS.items():
    prefix = table[name]
    meta = json.loads(Path(f"{prefix}.json").read_text())
    print("=" * 80, design)
    print("roles:", meta.get("roles"))
    print("field:", meta.get("field"))
    for key in ("columns", "notes", "wiring", "flow", "counts", "layer_traits", "bed_traits", "flow_per_demand_mm3_s_per_mm2", "made_this_far_beyond_the_field_mm", "timing_s", "cost", "crossings"):
        if key in meta:
            value = meta[key]
            text = json.dumps(value, default=float)
            print(key, ":", text[:3000])
    for key in ("feeding_pathways", "draining_pathways", "collecting_venules", "units"):
        if key in meta:
            value = meta[key]
            print(key, type(value).__name__, len(value))
            if isinstance(value, list):
                print("   first:", json.dumps(value[0], default=float)[:600])
            else:
                print("   ", json.dumps(value, default=float)[:1500])
    nodes, segments, _ = ix.load(prefix)
    if "role" in segments:
        roles = meta.get("roles")
        table = segments.assign(d=segments.radius * 2000).groupby(["role", "kind", "bed"]).d.agg(["size", "median", "min", "max"]).round(2)
        table.index = [((roles[str(r)] if isinstance(roles, dict) else roles[r]) if roles else r, k, b) for r, k, b in table.index]
        print(table.to_string())
