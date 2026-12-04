"""Internal sheet: OCTAGON superficial pictures at chosen levels of the line statistic (python -I -B)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
W = Path(__file__).resolve().parent.parent
s = json.load(open(W / "real_screen.json"))
sup = sorted([e for e in s["octagon"] if e["slab"] == "superficial"], key=lambda e: e["largest"])
want = [float(v) for v in sys.argv[2:]]
tiles = []
for w in want:
    e = min(sup, key=lambda e: abs(e["largest"] - w))
    im = np.asarray(Image.open(e["path"]).convert("L")).copy()
    print(round(e["largest"], 1), "row", e["row_at"], e["age"], e["subject"], e["eye"])
    im[e["row_at"], :6] = 255  # a tick at the left edge marks the row
    tiles.append(im)
Image.fromarray(np.concatenate(tiles, axis=1)).save(sys.argv[1])
