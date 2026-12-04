"""Giarratano regions: original and tracing, enlarged. args: DATA OUT ids..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
DATA, OUT = Path(sys.argv[1]), sys.argv[2]
base = DATA / "giarratano_edinburgh/unpacked"
ids = [int(a) for a in sys.argv[3:]]
print(sorted(p.name for p in (base / "original_images").iterdir())[:5], len(list((base / "original_images").iterdir())))
Z = 6
tiles = []
for i in ids:
    o = [p for p in (base / "original_images").iterdir() if p.stem == str(i)][0]
    s = [p for p in (base / "segmented_images").iterdir() if p.stem == str(i)][0]
    a = Image.open(o).convert("L"); b = Image.open(s).convert("L")
    print(i, a.size, b.size, np.asarray(b).mean() / 255)
    tiles.append(a.resize((a.width * Z, a.height * Z), Image.BICUBIC)); tiles.append(b.resize((b.width * Z, b.height * Z), Image.NEAREST))
w, h = tiles[0].size
sheet = Image.new("L", (len(ids) * (w + 6), 2 * h + 6), 255)
for k in range(len(ids)):
    sheet.paste(tiles[2 * k], (k * (w + 6), 0)); sheet.paste(tiles[2 * k + 1], (k * (w + 6), h + 6))
sheet.save(OUT)
