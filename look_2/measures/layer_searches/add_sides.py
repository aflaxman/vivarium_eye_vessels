"""Adds the count of the sides to the runs of a search that were made before it (from their pictures): python add_sides.py FOLDER"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from numbers14 import sides
n = 0
for p in sorted(Path(sys.argv[1]).glob("*_?.json")):
    d = json.loads(p.read_text()); q = p.with_suffix(".png")
    if "sides" in d["numbers"] or not q.exists():
        continue
    d["numbers"]["sides"] = sides(str(q)); p.write_text(json.dumps(d)); n += 1
print(n, "runs mended")
