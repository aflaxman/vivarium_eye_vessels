import sys
sys.path.insert(0, "measure_code")
import numpy as np
from collections import Counter
import measures as ms, realdata as rd
from sheet_tool import sheet
items = rd.scans("plex_6mm")
print(Counter(i["quality"] for i in items), Counter(i["quality"] for i in rd.scans("plex_3mm")))
tiles = []
for k in (2, 0, 10, 40):
    item = items[k]
    img = rd.read_grey(item["slabs"]["superficial"])
    valid = np.ones(img.shape, bool)
    w = ms.wide_vessels(img, item["um"], valid)
    print(k, item["quality"], "p50", np.median(img), "p99.5", np.percentile(img, 99.5), "V", None if w is None else w["V"], "wide mask share", None if w is None else w["mask"].mean())
    tiles.append((f"{k} {item['quality']}", img))
    if w is not None:
        tiles.append((f"{k} wide mask", 255.0 * w["mask"]))
sheet(tiles, 4, "work/dbg_plex6.png", scale=1)
