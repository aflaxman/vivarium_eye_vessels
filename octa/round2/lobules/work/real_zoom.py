"""Enlarged crops of real exports. args: DATA OUT eye_index slab(superf|prof) x0 y0 size(px) zoom"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
base = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
eyes = sorted(p.parent for p in base.rglob("angio3superf.tif"))
jobs = sys.argv[3:]
tiles = []
for k in range(0, len(jobs), 6):
    i, slab, x0, y0, size, zoom = jobs[k : k + 6]
    im = Image.open(eyes[int(i)] / f"angio3{slab}.tif").convert("L")
    x0, y0, size, zoom = int(x0), int(y0), int(size), int(zoom)
    tiles.append(im.crop((x0, y0, x0 + size, y0 + size)).resize((size * zoom, size * zoom), Image.LANCZOS))
w = Image.new("L", (sum(t.size[0] for t in tiles), max(t.size[1] for t in tiles)))
x = 0
for t in tiles:
    w.paste(t, (x, 0))
    x += t.size[0]
w.save(OUT)
