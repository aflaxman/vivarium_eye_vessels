"""lines_sheet.py OUT COLUMNS ZOOM PICTURE ... : the lines that shape.py finds in every picture (equal length per area), as thin white lines on black; closed (real scans may be among them)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import shape


def lines(path):
    a = np.asarray(Image.open(path).convert("L"), float); b = nd.zoom(a, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(b, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0
    edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; sk, q = shape.lines_of(k, t, ~dark & (away > 450) & edge); return sk[:600, :600]


if __name__ == "__main__":
    out, cols, zoom = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); pics = [np.clip(nd.gaussian_filter(lines(p).astype(float), 0.7) * 500, 0, 255) for p in sys.argv[4:]]; side = int(600 * zoom); rows = -(-len(pics) // cols); sheet = Image.new("L", (cols * (side + 8), rows * (side + 8)), 90)
    for i, p in enumerate(pics): sheet.paste(Image.fromarray(p.astype(np.uint8)).resize((side, side), Image.LANCZOS), ((i % cols) * (side + 8), (i // cols) * (side + 8)))
    sheet.save(out)
