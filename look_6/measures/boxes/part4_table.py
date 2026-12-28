"""The table of part 4: how far inside the border of the box in which the lines are laid (halo 1.5)
the beds still change when the box is 0.5 mm wider on every side."""
import json

import fields_of as f

done = json.load(open(f.HERE + "/part4.json"))
print("field | lines sup / mid / deep | lumens sup / mid / deep (> 1e-9) | factor (> 1e-9) | (> 0.001) | (> 0.01) | deep pieces alone of")
most = {}
for name, d in done.items():
    beds = [d[k] for k in ("superficial", "intermediate", "deep")]
    lines = [b.get("innermost", [0])[0] for b in beds]
    lumens = [b.get("lumen >1e-9", [0, 0])[1] for b in beds]
    fac = d["deep, factor for what drains"]
    factor = [fac.get(f"factor {k}", [0, 0])[1] for k in (">1e-9", ">0.001", ">0.01")]
    print(name, "|", " / ".join(f"{v:.2f}" for v in lines), "|", " / ".join(f"{v:.2f}" for v in lumens), "|", " | ".join(f"{v:.2f}" for v in factor), "|", d["deep"]["alone"], d["deep"]["pieces in the box"], "| lattice beyond", d["lattice beyond the box"])
    for k, v in (("lines", lines), ("lumens", lumens)):
        for bed, w in zip(("sup", "mid", "deep"), v):
            most.setdefault((k, bed), []).append(w)
    for k, w in zip(("factor > 1e-9", "factor > 0.001", "factor > 0.01"), factor):
        most.setdefault((k, "deep"), []).append(w)
for k, v in most.items():
    print(k, f"{min(v):.3f} to {max(v):.3f} mm, {sum(w >= 1.58 for w in v)} of {len(v)} at 1.58 mm or more")
