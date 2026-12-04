"""Measurement: how does the grey level change towards the edge of the picture, real and rendered? (python -I -B)

Mean grey of the line at distance d from each edge over the mean of the picture inside 24 pixels of the edge,
averaged over the pictures of a group. Decides how many pixels the tile export has to cut."""
import json, glob, sys
from pathlib import Path
import numpy as np
from PIL import Image
W = Path(__file__).resolve().parent.parent
scan = json.load(open(W / "real_scan.json"))
groups = {
    "OCTAGON superficial": [e["path"] for e in scan["octagon"] if e["slab"] == "superficial"],
    "OCTAGON deep": [e["path"] for e in scan["octagon"] if e["slab"] == "deep"],
    "AROMA Good superficial": [a["superficial"]["path"] for a in scan["aroma"] if (a["grades"] or {}).get("N") == "Good"],
    "AROMA Good deep": [a["deep"]["path"] for a in scan["aroma"] if (a["grades"] or {}).get("N") == "Good"],
}
for proto in ("physics", "export"):
    for device in ("triton", "plex"):
        for slab in ("superficial", "deep"):
            paths = sorted(glob.glob(str(W / "raw" / f"{proto}_*_{device}_{slab}_seed*.png")))
            if paths:
                groups[f"{proto} {device} {slab}"] = paths
D = (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16)
print(f"{'group':28s} {'n':>3s} edge  " + " ".join(f"d={d:<3d}" for d in D))
for name, paths in groups.items():
    acc = {"left/right": [], "top/bottom": []}
    for p in paths:
        a = np.asarray(Image.open(p).convert("L"), dtype=float)
        inner = a[24:-24, 24:-24].mean()
        acc["left/right"].append([(a[:, d].mean() + a[:, -1 - d].mean()) / 2 / inner for d in D])
        acc["top/bottom"].append([(a[d].mean() + a[-1 - d].mean()) / 2 / inner for d in D])
    for edge, v in acc.items():
        m = np.mean(v, axis=0)
        print(f"{name:28s} {len(paths):3d} {edge:10s} " + " ".join(f"{x:5.2f}" for x in m))
