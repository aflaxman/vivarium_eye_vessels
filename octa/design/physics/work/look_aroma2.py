import sys
from pathlib import Path
import numpy as np
from PIL import Image
data = Path(sys.argv[1]); out = Path(sys.argv[2])
root = data / "aroma/unpacked/AROMA_train"
folders = sorted(p for p in root.iterdir() if p.is_dir())
print(len(folders))
picked = []
for f in folders:
    sup = [q for q in f.iterdir() if "_SuperficialAngioEnface__" in q.name and "Map" not in q.name and "Trace" not in q.name]
    if sup and "(3mmx3mm)" in sup[0].name:
        picked.append(sup[0])
print(len(picked))
tiles = []
for p in picked[:12]:
    a = np.asarray(Image.open(p).convert("L"))
    c = a[130:170, 130:170]
    print(p.parent.name[:14], a.shape, "frac0 %.3f" % (a == 0).mean(), "centre mean %.1f sd %.1f" % (c.mean(), c.std()), "p50 %d p99 %d max %d" % (np.percentile(a, 50), np.percentile(a, 99), a.max()))
    tiles.append(a)
sheet = np.zeros((3 * 300, 4 * 300), np.uint8)
for i, a in enumerate(tiles):
    sheet[(i // 4) * 300:(i // 4 + 1) * 300, (i % 4) * 300:(i % 4 + 1) * 300] = a
Image.fromarray(sheet).save(out / "look_aroma_12.png")
