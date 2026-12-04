"""(second agent) my own largest circle beside jb_holes.py's, eye 6803 at 6 mm"""
import json, re
from pathlib import Path
J = Path(__file__).resolve().parent.parent
r = json.load(open(J / "rec" / "holes" / "e6803.json"))
out = []
for st, theirs in (("G", "F"), ("A", "A")):
    p = J / "rec" / "break" / f"owncircle_{st}_e6803_f6.txt"
    if p.exists():
        m = re.search(r"the largest circle ([0-9.]+) um across at \(([-0-9.]+), ([-0-9.]+)\)", p.read_text())
        c = r["views"]["bed1"][theirs]["three_largest_circles (um across, x, y, where)"][0]
        if m:
            out.append(f"order {st}: mine {m.group(1)} um at ({m.group(2)}, {m.group(3)}) mm; `jb_holes.py` ({'F, whose superficial bed is G' + chr(39) + 's' if st == 'G' else 'A'}) {c[0]} um at ({c[1]}, {c[2]}) mm")
print("  " + ("; ".join(out) if out else "(not run yet)") + ".")
