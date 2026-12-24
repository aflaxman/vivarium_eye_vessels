"""Adds the groups wander and voids to the numbers of pictures checked before: python with_new_groups.py FOLDER"""
import json, sys
from pathlib import Path
from outline import G
from voids import voids
from wander import wander
for p in sorted(Path(sys.argv[1]).glob("*.json")):
    q = json.loads(p.read_text()); png = p.with_suffix(".png")
    if "voids" not in q["numbers"] and png.exists():
        w = wander(G(png)); q["numbers"]["wander"] = [float(v) for v in [*w["along_px"][:2], *w["across_px"][:3]]]; q["numbers"]["voids"] = [float(v) for v in voids(G(png))[:8]]; p.write_text(json.dumps(q))
