"""First look at real slabs: OCTAGON 3 mm superficial and deep, zoomed crops, Giarratano tracings."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
OUT = OCTA / "round2/sprouts/work/look"
root = OCTA / "data/octagon/unpacked/OCTAGON2.0/health_labeled"
sup = sorted(root.rglob("angio3superf.tif"))
deep = sorted(root.rglob("angio3prof.tif"))
print(len(sup), len(deep))

def read(p):
    with Image.open(p) as im:
        return np.asarray(im.convert("L"))

def sheet(paths, name, zoom=3, cols=4):
    tiles = [np.kron(read(p), np.ones((zoom, zoom), np.uint8)) for p in paths]
    h, w = tiles[0].shape
    rows = (len(tiles) + cols - 1) // cols
    canvas = np.zeros((rows * (h + 6), cols * (w + 6)), np.uint8)
    for k, t in enumerate(tiles):
        r, c = divmod(k, cols)
        canvas[r * (h + 6): r * (h + 6) + h, c * (w + 6): c * (w + 6) + w] = t
    Image.fromarray(canvas).save(OUT / name)

pick = [0, 7, 14, 21]
sheet([sup[i] for i in pick], "octagon_sup4.png", 3, 2)
sheet([deep[i] for i in pick], "octagon_deep4.png", 3, 2)
# zoomed centre crops: 1.5 mm about the centre at 6x
def crop_sheet(paths, name):
    tiles = []
    for p in paths:
        a = read(p)
        c = a[80:240, 80:240]
        tiles.append(np.asarray(Image.fromarray(c).resize((960, 960), Image.LANCZOS)))
    canvas = np.zeros((966 * 1, 966 * len(tiles)), np.uint8)
    for k, t in enumerate(tiles):
        canvas[0:960, k * 966: k * 966 + 960] = t
    Image.fromarray(canvas).save(OUT / name)
crop_sheet([sup[0], sup[14]], "octagon_sup_zoom.png")
crop_sheet([deep[0], deep[14]], "octagon_deep_zoom.png")
# Giarratano: images and labels side by side, 12 regions at 5x
g = OCTA / "data/giarratano_edinburgh/unpacked"
print(sorted(p.name for p in g.iterdir()))
