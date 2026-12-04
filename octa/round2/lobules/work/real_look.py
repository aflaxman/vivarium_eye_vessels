"""Sheet of real exports: OCTAGON superficial and deep of two eyes, enlarged."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2])
base = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
eyes = sorted(p.parent for p in base.rglob("angio3superf.tif"))
print(len(eyes))
pick = [eyes[i] for i in (int(a) for a in sys.argv[3:])]
tiles = []
for e in pick:
    for name in ("angio3superf.tif", "angio3prof.tif"):
        im = Image.open(e / name).convert("L")
        print(e.relative_to(base), name, im.size)
        tiles.append(im.resize((960, 960), Image.BICUBIC))
w = Image.new("L", (960 * 2, 960 * len(pick)))
for i, t in enumerate(tiles):
    w.paste(t, ((i % 2) * 960, (i // 2) * 960))
w.save(OUT)
