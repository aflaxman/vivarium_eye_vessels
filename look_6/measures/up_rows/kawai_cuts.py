"""kawai_cuts.py : the fifth published picture (panel A of figure 1 of Kawai et al. 2021) cut out of the two versions of the figure that are at hand, in memory alone; CUTS names every cut.
A yellow square and the letter A are drawn on the panel. "grey": as it is printed; "blue": the blue channel alone, in which a yellow line has no light, so that the square is gone and the letter stays; "rows": the square's own columns and rows laid anew from those beside them.
As a program: line_wander (vnv/octa_measures.py) of every cut, beside what docs/validation.md, 7.1, gives of the file of the first day (234 x 234 pixels)"""
import sys
import numpy as np
from PIL import Image
D = "SCRATCH/dl_articles/kawai/"
FILES = {"small": (D + "tvst-10-13-16-f001.jpg", 232, 25), "large": (D + "pdfimg/k-001.jpg", 464, 50)}
B, Z = Image.BICUBIC, Image.LANCZOS


def panel(which, how):
    path, w, c = FILES[which]; rgb = np.asarray(Image.open(path).convert("RGB")).astype(int)[:w, :w]; g = np.asarray(Image.open(path).convert("L"))[:w, :w].copy()
    if how == "grey": return Image.fromarray(g)
    if how == "blue": return Image.fromarray(rgb[..., 2].astype(np.uint8))
    s = rgb[..., :2].min(2) - rgb[..., 2]; line = s > 30; g = g.astype(float); q = g.copy(); yy, xx = np.nonzero(line)
    # a pixel of the line: the mean of the nearest free pixels on either side, across the line (the way in which fewer pixels of it lie)
    for y, x in zip(yy, xx):
        best = None
        for dy, dx in ((0, 1), (1, 0)):
            a = [k for k in range(1, 9) if 0 <= y - k * dy and 0 <= x - k * dx and not line[y - k * dy, x - k * dx]][:1]; b = [k for k in range(1, 9) if y + k * dy < w and x + k * dx < w and not line[y + k * dy, x + k * dx]][:1]
            if a and b and (best is None or a[0] + b[0] < best[0]): best = (a[0] + b[0], (g[y - a[0] * dy, x - a[0] * dx] * b[0] + g[y + b[0] * dy, x + b[0] * dx] * a[0]) / (a[0] + b[0]))
        if best: q[y, x] = best[1]
    return Image.fromarray(np.rint(q).astype(np.uint8))


CUTS = {}
for _w in ("small", "large"):
    for _h in ("grey", "blue", "rows"):
        CUTS[f"{_w} {_h}"] = lambda w=_w, h=_h: panel(w, h)
        CUTS[f"{_w} {_h} 234"] = lambda w=_w, h=_h: panel(w, h).resize((234, 234), B if w == "small" else Z)


def at_300(im): return np.asarray(im if im.size == (300, 300) else im.resize((300, 300), B))


if __name__ == "__main__":
    from wander import wander
    f = lambda v: " ".join(f"{q:6.3f}" for q in v)
    print("the file of the first day (docs, 7.1): along  0.16   0.18 | across  0.24   0.30   0.27   0.25   0.23")
    for n, c in CUTS.items():
        im = c(); w = wander(np.asarray(im)); print(f"{n:16s} {str(im.size):12s} along {f(w['along_px'])} | across {f(w['across_px'])}")
