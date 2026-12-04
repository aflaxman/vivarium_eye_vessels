"""Grey-level statistics of the real exports, per source and slab (python -I)."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DATA = Path(sys.argv[1])
TABLE = Path(sys.argv[2])


def stats(paths):
    rows = []
    for p in paths:
        with Image.open(p) as im:
            g = np.asarray(im.convert("L"), dtype=float)
        hist = np.bincount(g.astype(int).ravel(), minlength=256)
        used = np.nonzero(hist)[0]
        gaps = int(((hist[used.min():used.max() + 1]) == 0).sum())
        rows.append([g.mean(), np.median(g), g.std(), np.percentile(g, 1), np.percentile(g, 99), np.percentile(g, 99.9), g.max(), np.mean(g == 0), np.mean(g == 255), gaps])
    return np.array(rows)


names = ["mean", "median", "sd", "p1", "p99", "p99.9", "max", "zero", "sat", "empty levels"]
root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
groups = {"octagon superf": sorted(root.glob("*/*/*/angio3superf.tif")), "octagon prof": sorted(root.glob("*/*/*/angio3prof.tif"))}
table = {r["id"]: r for r in json.loads(TABLE.read_text())}
sup, deep = [], []
for part in ("AROMA_train", "AROMA_test"):
    for folder in sorted(p for p in (DATA / "aroma/unpacked" / part).iterdir() if p.is_dir()):
        r = table.get(hashlib.sha256(folder.name.encode()).hexdigest()[:8])
        if r is None or r["field"] != "3mm" or r["grades"].get("Global quality") != "Good":
            continue
        for p in folder.iterdir():
            if "(3mmx3mm)" in p.name and "_SuperficialAngioEnface__" in p.name:
                sup.append(p)
            if "(3mmx3mm)" in p.name and "_DeepAngioEnfaceProjectionRemoved__" in p.name:
                deep.append(p)
groups["aroma superficial (Good)"] = sup
groups["aroma deep (Good)"] = deep
for name, paths in groups.items():
    s = stats(paths)
    print(f"== {name}: n={len(paths)}")
    for i, column in enumerate(names):
        v = s[:, i]
        print(f"   {column:13s} mean {v.mean():8.3f} sd {v.std():7.3f} min {v.min():8.3f} p10 {np.percentile(v,10):8.3f} median {np.median(v):8.3f} p90 {np.percentile(v,90):8.3f} max {v.max():8.3f}")
