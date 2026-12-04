"""A labelled sample of the tiles of the blind panel on the two instrument prototypes."""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

judging, out, design, eye = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
rows = json.load(open(judging + "/key/key.json"))
INK, MUTED = "#191919", "#666666"
columns = [
    ("real", "Topcon", None, "real export (Topcon)"),
    ("rendered", "Topcon", "physics", "rendered: thin-volume prototype"),
    ("rendered", "Topcon", "export", "rendered: picture-plane prototype"),
    ("real", "Zeiss", None, "real export (Zeiss)"),
    ("rendered", "Zeiss", "physics", "rendered: thin-volume prototype"),
    ("rendered", "Zeiss", "export", "rendered: picture-plane prototype"),
]


def pick(kind, device, instrument, slab):
    for row in rows:
        if row["real_or_rendered"] != kind or row["slab"] != slab or device not in row["device"]:
            continue
        if kind == "real":
            return row
        if row["source_or_instrument"] == instrument and row["capillary_design"] == design and row["eye"] == eye:
            return row
    raise LookupError((kind, device, instrument, slab))


fig, axes = plt.subplots(2, 6, figsize=(18, 6.9))
fig.subplots_adjust(left=0.03, right=0.997, top=0.86, bottom=0.03, wspace=0.03, hspace=0.1)
for r, slab in enumerate(("superficial", "deep")):
    for c, (kind, device, instrument, name) in enumerate(columns):
        row = pick(kind, device, instrument, slab)
        ax = axes[r, c]
        ax.imshow(Image.open(f"{judging}/tiles/{row['tile']}").convert("L"), cmap="gray", vmin=0, vmax=255)
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        if r == 0:
            ax.set_title(name, fontsize=10, color=INK, loc="left", pad=6)
        if c == 0:
            ax.set_ylabel(slab + " slab", fontsize=10.5, color=INK)
fig.text(0.03, 0.955, "The two instrument prototypes on the same simulated eye, beside a real scan of each device",
         fontsize=14, weight="bold", color=INK, ha="left")
fig.text(0.03, 0.915, f"Twelve of the 72 tiles of the blind panel on the instrument: central 3 x 3 mm, capillary design '{design}', eye {eye}. "
         "Raters see the tiles unlabelled and shuffled.", fontsize=9.5, color=MUTED, ha="left")
fig.savefig(out, dpi=140, facecolor="white")
print("saved", out)
