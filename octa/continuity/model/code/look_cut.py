"""For the eye: regions of 0.9 mm (91 x 91 px) of real AngioVue pictures (Giarratano, development part) beside the
same size cut from renderings; each as it is, and as the bright phase at the cut that leaves 15 mm/mm2 of centre
line, with the closed dark cells marked. Pixels enlarged five times without interpolation."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import cont_measures as cm
import pictures as pc
import run_measure as rm
rd = pc.rd
K = 5

def cut_for(img, um, target=15.0):
    m = cm.measure_bed(img, um, None)
    return m["cut_for_15mm"], m["W"]

def panel(img, um):
    img = np.asarray(img, float)
    cut, w = cut_for(img, um)
    cut = 0.4 if cut is None or not np.isfinite(cut) else cut
    bright = img >= cut * w
    cells = cm.closed_cells(bright, um, detail=True)
    labels, n = ndi.label(~bright, structure=cm.FOUR)
    size = np.bincount(labels.ravel(), minlength=n + 1)
    edge = np.zeros(n + 1, bool)
    for side in (labels[0], labels[-1], labels[:, 0], labels[:, -1]):
        edge[np.unique(side)] = True
    area = size * um * um
    closed = (~edge) & (area >= cm.CELL_LEAST_UM2) & (area <= cm.CELL_MOST_UM2)
    closed[0] = False
    rgb = np.zeros(img.shape + (3,), np.uint8)
    rgb[bright] = (235, 235, 235)
    rgb[closed[labels] & ~bright] = (40, 90, 200)
    grey = np.clip(img / w * 200.0, 0, 255).astype(np.uint8)
    up = lambda a: np.kron(a, np.ones((K, K), a.dtype)) if a.ndim == 2 else np.kron(a, np.ones((K, K, 1), a.dtype))
    return up(np.stack([grey] * 3, axis=-1)), up(rgb), cut, cells.get("closed_share", float("nan"))

def main():
    variants = sys.argv[1:] or ["A0", "VLB"]
    tiles = []
    items = pc.giarratano()
    um = items[0]["um"]
    for item in [i for i in items if i["key"] in ("3", "9", "17")]:
        tiles.append((f"real, Giarratano region {item['key']}", rd.read_grey(item["slabs"]["superficial"])))
    for variant in variants:
        f = HERE / "work" / "renders" / "angiovue_3mm" / variant / "lobules_6001_3__s1__superficial.png"
        sup = rd.read_grey(f)
        reg = pc.regions(sup, um, "angiovue_3mm")
        cuts = rm.region_tiles(sup, reg["zone_row"], reg["zone_col"])
        for name in ("up", "right"):
            tiles.append((f"rendered lobules 6001 {variant}, {name}", cuts[name]))
    side = 91 * K
    sheet = Image.new("RGB", ((side + 8) * len(tiles) + 8, 2 * side + 60), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    for k, (name, img) in enumerate(tiles):
        g, b, cut, share = panel(img, um)
        x = 8 + k * (side + 8)
        sheet.paste(Image.fromarray(g), (x, 22)); sheet.paste(Image.fromarray(b), (x, side + 44))
        draw.text((x, 6), name, fill=(255, 255, 255)); draw.text((x, side + 28), f"cut {cut:.3f} W; closed share {share:.3f}", fill=(255, 255, 255))
    out = HERE / "work" / ("look_cut_" + "_".join(variants) + ".png")
    sheet.save(out); print(out)
main()
