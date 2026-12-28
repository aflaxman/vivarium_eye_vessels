"""Part 3, summed over the beds that were cut: by how far the bed lies from the fovea."""
import json

import fields_of as f

done = json.load(open(f.HERE + "/part3.json"))
GROUPS = {
    "about the fovea (centre within 3 mm)": lambda x, y, on: (x * x + y * y) ** 0.5 <= 3.0 and not on,
    "on and beside the nerve head": lambda x, y, on: on,
    "far from the fovea (6 mm and more)": lambda x, y, on: (x * x + y * y) ** 0.5 >= 6.0 and not on,
    "between": lambda x, y, on: 3.0 < (x * x + y * y) ** 0.5 < 6.0 and not on,
    "all": lambda x, y, on: True,
}
for group, holds in GROUPS.items():
    names = []
    for name in done:
        seed, x, y = name.split("_")[:3]
        if holds(float(x), float(y), 4.0 < float(x) < 5.0 and abs(float(y)) < 1.0):
            names.append(name)
    if not names:
        continue
    print(group, ":", ", ".join(names))
    for side in (0.8, 0.4):
        for far in (1.0, 1.2, 1.3, 1.5):
            rows = [r for n in names for r in done[n]["rows"] if r["side"] == side and r["about"] == far]
            other = [r for r in rows if r["others"]]
            print(
                f"   {side} mm, {far} mm about: {len(other)} of {len(rows)} squares; {sum(r['others'] for r in other)} of "
                f"{sum(r['pieces'] for r in rows)} pieces; by {100 * max([r['by'] for r in other], default=0):.2g} % at the most"
            )
