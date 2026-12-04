"""How a rendered scan shows the places where one order has a hole in the superficial bed that the other has not.

    python jb_picplaces.py EYE HOLES.json NETWORK_PREFIX OUT.json [--png PNG] NAME=PICTURES.npz [NAME=...]

Places: the three largest circles of the view 'bed1' (the superficial bed alone) of state A in HOLES.json at which state F holds
a circle less than half as wide (a hole that only order A has), and, as a yardstick, the three largest circles that A and F share.
For every picture (jb_render.py: plex_6mm, 500 x 500 pixels of 12 um, the pictures 'superficial' and 'all'): the mean of the picture
inside the circle over the median of the same picture in the ring of 1.5 to 3 mm outside the lumens of drawn vessels of 25 um and
more. 1 = as bright as the ground of capillaries around; the avascular zone of the same picture is given for comparison (the mean
within 0.15 mm of the foveal centre over the same median). The instrument code is unfinished (its presets are start values):
a look, not a measurement of a device."""
import json
import sys
from pathlib import Path

import numpy as np

import jd_gaps as G

PX = 0.012
args = sys.argv[1:]
png = None
if "--png" in args:
    k = args.index("--png")
    png = args[k + 1]
    del args[k : k + 2]
eye, holes_path, prefix, out = args[:4]
pictures = dict(a.split("=", 1) for a in args[4:])
holes = json.load(open(holes_path))
cross = holes["largest_circles_and_the_same_place_in_the_other_states"]
only_a = [c for c in cross["bed1|A"] if c["the_same_place_in"]["F"] < 0.5 * c["um"]]
shared = [c for c in cross["bed1|A"] if c["the_same_place_in"]["F"] >= 0.9 * c["um"]]
net = G.load(prefix)
grid = G.Grid(net["meta"])
drawn = net["role"] == 0
lo, n4 = int(round(0.4 / G.H)), int(round(6.0 / G.H))
coarse = lambda m: m[lo : lo + n4, lo : lo + n4].reshape(500, 3, 500, 3).any(axis=(1, 3))
drawn_c = coarse(grid.lumens(net, drawn))
large_c = coarse(grid.lumens(net, drawn & (2000 * net["radius"] >= G.LARGE_UM)))
centres = (np.arange(500) + 0.5) * PX - 3.0
px, py = np.meshgrid(centres, centres)
r = np.hypot(px, py)
result = {"eye": int(eye), "places_only_A": only_a, "places_shared": shared, "pictures": {}}
turn = None
shown = {}
for name, path in pictures.items():
    data = np.load(path)
    row = {}
    for which in ("superficial", "all"):
        img = np.asarray(data[which], float)
        if turn is None:
            best = None
            for k in range(4):
                for flip in (False, True):
                    cand = np.rot90(img, k)
                    cand = cand[:, ::-1] if flip else cand
                    score = float(cand[drawn_c].mean() - cand[~drawn_c].mean())
                    if best is None or score > best[0]:
                        best = (score, k, flip)
            turn = best[1:]
        img = np.rot90(img, turn[0])
        img = img[:, ::-1] if turn[1] else img
        ground = float(np.median(img[(r >= 1.5) & (r < 3.0) & ~large_c]))
        item = {"median_of_the_ground": round(ground, 2), "avascular_zone_over_the_ground": round(float(img[r < 0.15].mean()) / ground, 3)}
        for label, places in (("only_A", only_a), ("shared", shared)):
            item[label] = [round(float(img[(np.hypot(px - c["x"], py - c["y"]) <= c["um"] / 2000.0) & ~large_c].mean()) / ground, 3) for c in places]
        row[which] = item
        if which == "superficial":
            shown[name] = img
    result["pictures"][name] = row
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(result, indent=1) + "\n")
if png and only_a:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(shown)
    half = 50
    fig, axes = plt.subplots(len(only_a), len(names), figsize=(3.3 * len(names), 3.5 * len(only_a)), dpi=110, squeeze=False)
    for i, c in enumerate(only_a):
        cj, ci = int((c["x"] + 3.0) / PX), int((c["y"] + 3.0) / PX)
        i0, j0 = max(ci - half, 0), max(cj - half, 0)
        for j, name in enumerate(names):
            ax = axes[i, j]
            crop = shown[name][i0 : ci + half, j0 : cj + half]
            ax.imshow(crop, cmap="gray", vmin=0, vmax=255, origin="lower", interpolation="nearest")
            ax.add_patch(plt.Circle((cj - j0, ci - i0), c["um"] / 2000.0 / PX, fill=False, color="#ffd43b", lw=0.8))
            ax.set_title(f"{name} at ({c['x']}, {c['y']}) mm; circle {c['um']} um", fontsize=8)
            ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"Simulated eye {eye}: 1.2 mm crops of one rendered scan per state (side-branch instrument code, plex_6mm, 'superficial'); the circle is the hole of order A in the superficial bed", fontsize=8)
    fig.tight_layout()
    fig.savefig(png)
for name, row in result["pictures"].items():
    print("places eye", eye, name, "| superficial: only A", row["superficial"]["only_A"], "shared", row["superficial"]["shared"], "zone", row["superficial"]["avascular_zone_over_the_ground"],
          "| all: only A", row["all"]["only_A"], "shared", row["all"]["shared"], "zone", row["all"]["avascular_zone_over_the_ground"])
