"""A labelled sample of the tiles of the blind panel on the capillary designs (Topcon pattern)."""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

judging, out = sys.argv[1], sys.argv[2]
key = json.load(open(judging + "/key/key.json"))
rows = key["tiles"] if "tiles" in key else next(v for v in key.values() if isinstance(v, list))
INK, MUTED = "#191919", "#666666"
columns = [
    ("real", None, "real export (Topcon, healthy eye)"),
    ("simulated", "mesh", "simulated: design 'mesh'"),
    ("simulated", "units", "simulated: design 'units'"),
    ("simulated", "growth", "simulated: design 'growth'"),
    ("simulated", "standin", "simulated: crude stand-in (control)"),
]


def pick(kind, design, slab):
    for row in rows:
        if row["real_or_simulated"] != kind or row["slab"] != slab:
            continue
        if kind == "real" and "OCTAGON" in row["source"]:
            return row
        if kind == "simulated" and row["design"] == design and row["preset"] == "triton_3mm" and "2001" in row["eye"]:
            return row
    raise LookupError((kind, design, slab))


fig, axes = plt.subplots(2, 5, figsize=(15, 6.9))
fig.subplots_adjust(left=0.035, right=0.995, top=0.86, bottom=0.03, wspace=0.03, hspace=0.12)
for r, slab in enumerate(("superficial", "deep")):
    for c, (kind, design, name) in enumerate(columns):
        row = pick(kind, design, slab)
        ax = axes[r, c]
        ax.imshow(Image.open(f"{judging}/tiles/{row['tile']}").convert("L"), cmap="gray", vmin=0, vmax=255)
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        if r == 0:
            ax.set_title(name, fontsize=10.5, color=INK, loc="left", pad=6)
        if c == 0:
            ax.set_ylabel(slab + " slab", fontsize=10.5, color=INK)
fig.text(0.035, 0.955, "Ten of the 64 tiles that blind raters are scoring: one real scan and the three capillary designs",
         fontsize=14, weight="bold", color=INK, ha="left")
fig.text(0.035, 0.915, "Central 3 x 3 mm, simulated eye 2001 through the thin-volume instrument prototype with its Topcon preset. "
         "Raters see the tiles unlabelled and shuffled, with as many real as simulated ones.",
         fontsize=9.5, color=MUTED, ha="left")
fig.savefig(out, dpi=150, facecolor="white")
print("saved", out)
