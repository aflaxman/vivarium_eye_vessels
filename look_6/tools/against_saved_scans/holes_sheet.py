"""holes_sheet.py OUT COLUMNS PICTURE ... : closed sheet: every saved scan twice as large (the inner 1.8 mm), the lines found at equal length in yellow, the outline of the dark middle in blue, and in red what lies farther than 60 um from every line within 300 um of it (the measure hole_over60_near of shape.py)."""
import os, sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw
from shape import *
out_, cols, T = sys.argv[1], int(sys.argv[2]), []
for path in sys.argv[3:]:
    a = np.asarray(Image.open(path).convert("L"), float); a = nd.zoom(a, UP, order=3, mode="nearest"); h, w = a.shape; k, t = ridges(nd.gaussian_filter(a, 0.6)); dark = middle_of(k); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge; sk, q = lines_of(k, t, out); gap = nd.distance_transform_edt(~sk) * UM; near = ~dark & (away > 20) & (away < 300) & edge; bad = near & (gap > 60)
    rgb = np.repeat(np.clip(a, 0, 255)[..., None], 3, 2).astype(np.uint8); rgb[sk] = (230, 200, 60); rgb[nd.binary_dilation(bad) & ~sk] = (200, 40, 40); rgb[nd.binary_dilation(dark) & ~dark] = (60, 140, 255)
    r, c = np.nonzero(dark); m = int(900 / UM); y, x = int(np.clip(r.mean(), m, h - m)), int(np.clip(c.mean(), m, w - m)); im = Image.fromarray(rgb[y - m:y + m, x - m:x + m]).resize((560, 560), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), f"{os.path.basename(path)[:22]} {100 * bad.sum() / near.sum():.1f}%", fill=(255, 255, 255)); T.append(np.asarray(im))
rows = [np.concatenate(T[i:i + cols] + [np.zeros_like(T[0])] * (cols - len(T[i:i + cols])), 1) for i in range(0, len(T), cols)]; Image.fromarray(np.concatenate(rows)).save(out_)
