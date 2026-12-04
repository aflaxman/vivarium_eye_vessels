"""A look at pixels: the same size of field from a real Triton scan (OCTAGON, open data) and from renderings,
each pixel enlarged eight times without interpolation. Not a measure; for the eye."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import pictures as pc
rd = pc.rd

def crop(img, r0, c0, n=64, k=8):
    part = np.asarray(img)[r0:r0 + n, c0:c0 + n]
    return np.kron(part, np.ones((k, k))).astype(np.uint8)

def main():
    slab = sys.argv[1] if len(sys.argv) > 1 else "superficial"
    out_name = sys.argv[2] if len(sys.argv) > 2 else f"look_pixels_triton_{slab}.png"
    variants = sys.argv[3:] or ["A0", "VLB"]
    reals = rd.scans("triton_3mm")
    tiles, names = [], []
    for item in (reals[3], reals[11]):
        tiles.append(crop(rd.read_grey(item["slabs"][slab]), 40, 200)); names.append("real OCTAGON " + slab)
    for variant in variants:
        f = HERE / "work" / "renders" / "triton_3mm" / variant / f"lobules_6001_3__s1__{slab}.png"
        if f.exists():
            tiles.append(crop(rd.read_grey(f), 40, 200)); names.append(f"rendered lobules 6001 {variant}")
    w = sum(t.shape[1] for t in tiles) + 8 * (len(tiles) + 1)
    sheet = Image.new("L", (w, tiles[0].shape[0] + 30), 30)
    draw = ImageDraw.Draw(sheet)
    x = 8
    for t, name in zip(tiles, names):
        sheet.paste(Image.fromarray(t), (x, 24)); draw.text((x, 6), name, fill=255); x += t.shape[1] + 8
    sheet.save(HERE / "work" / out_name)
    print(HERE / "work" / out_name)
main()
