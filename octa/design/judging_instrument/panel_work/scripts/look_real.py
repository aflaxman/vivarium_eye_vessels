"""A look at real exports at native pixels (internal sheet; run with python -I -B). look_real.py OUT.png"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
d = json.load(open(Path(__file__).resolve().parent.parent / "real_scan.json"))
pick_o = [e for e in d["octagon"] if (e["age"], e["subject"], e["eye"]) in (("10-19", "1", "ojo derecho"), ("40-49", "2", "ojo derecho"))]
good = [a for a in d["aroma"] if (a["grades"] or {}).get("N") == "Good" and a["eye_in_name"] == "OD"]
tiles = []
for e in sorted(pick_o, key=lambda e: (e["age"], e["slab"] != "superficial")):
    tiles.append(np.asarray(Image.open(e["path"]).convert("L")))
for a in good[:2]:
    for slab in ("superficial", "deep"):
        im = np.asarray(Image.open(a[slab]["path"]).convert("L"))
        tiles.append(np.pad(im, ((0, 20), (0, 20))))
sheet = np.concatenate([np.concatenate(tiles[:4], axis=1), np.concatenate(tiles[4:8], axis=1)], axis=0)
Image.fromarray(sheet).save(sys.argv[1])
print(sheet.shape)
