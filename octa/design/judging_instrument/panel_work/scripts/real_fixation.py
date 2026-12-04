"""How far from the middle of the field is the avascular zone in real 3 mm scans? (python -I -B)

The centre of the zone is taken as the darkest place of the superficial picture after a Gaussian blur of 90 um,
searched within 0.75 mm of the middle. Measured on every good right-eye candidate, not only the chosen ones."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
W = Path(__file__).resolve().parent.parent
screen = json.load(open(W / "real_screen.json"))
sel = json.load(open(W / "real_selection.json"))
chosen = {e["superficial"]["path"] for e in sel["octagon"] + sel["aroma"]}

def offset(path, pixels):
    a = np.asarray(Image.open(path).convert("L"), dtype=float)
    um = 3000.0 / pixels
    s = ndimage.gaussian_filter(a, 90.0 / um)
    yy, xx = np.indices(a.shape)
    c = (pixels - 1) / 2
    s[np.hypot(xx - c, yy - c) * um > 750.0] = np.inf
    r, col = np.unravel_index(np.argmin(s), s.shape)
    return (col - c) * um / 1000.0, (c - r) * um / 1000.0   # x to the right, y up (mm)

out = {}
for name, entries, pixels in (("OCTAGON", [e for e in screen["octagon"] if e["slab"] == "superficial"], 320), ("AROMA", [a["superficial"] for a in screen["aroma"] if a["quality"] == "Good"], 300)):
    v = np.array([offset(e["path"], pixels) for e in entries])
    r = np.hypot(v[:, 0], v[:, 1])
    picked = np.array([offset(e["path"], pixels) for e in entries if e["path"] in chosen])
    out[name] = {"n": len(v), "sd_x": float(v[:, 0].std()), "sd_y": float(v[:, 1].std()), "mean_x": float(v[:, 0].mean()), "mean_y": float(v[:, 1].mean()), "median_r": float(np.median(r)), "p90_r": float(np.percentile(r, 90)), "max_r": float(r.max())}
    print(name, {k: round(x, 3) if isinstance(x, float) else x for k, x in out[name].items()})
    print("   chosen eyes (x, y mm):", [(round(a, 2), round(b, 2)) for a, b in picked])
(W / "real_fixation.json").write_text(json.dumps(out, indent=1))
