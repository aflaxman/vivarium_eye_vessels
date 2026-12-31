"""fit12.py CONFIG.json : fit9.py with eight more measures of the upper picture (scanlines.py): the lean, the bright specks and the stripes of its dark middle, and how far a row lies beside the one before it. Everything else as there."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import fit9, scanlines
import numpy as np
SCAN = {"middle: skew": 1.0, "middle: specks over 0.45 a mm2": 0.7, "middle: spread of row means / lines": 0.5, "middle: rows / cols": 0.5, "middle: darkest row / median row": 0.5, "middle: along 4": 0.5, "rows/cols: spread": 0.5, "rows: spread of the shift, px": 0.5}
own, wanted_9 = fit9.squares.one, fit9.wanted


class Squares:
    """squares.one, which also keeps what scanlines reads of an upper picture: fit9 calls it last for every slab, while the file is there."""
    last = {}

    def __getattr__(self, n): return getattr(OWN, n)

    @staticmethod
    def one(f):
        if f.endswith("_superficial.png") and "/fit/" in f:
            r = scanlines.one(f); Squares.last = {k: float(r.get(k, np.nan)) for k in SCAN}
        return own(f)


OWN = fit9.squares; fit9.squares = Squares(); measured_9 = fit9.measured


def measured(im, tag, which, base=None):
    Squares.last = {}; o, base = measured_9(im, tag, which, base)
    if "superficial" in which: o["scan"] = dict(Squares.last)
    return o, base


def wanted(c):
    want = wanted_9(c); real = json.load(open("/dev/shm/d/c11/looks/scanlines_up.json"))["real"].values()
    for n, w in SCAN.items():
        v = np.array([q.get(n, np.nan) for q in real], float); v = v[np.isfinite(v)]; want.append(("scan", n, np.median(v), max((np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, 1e-9), w * c.get("scan", 1.0)))
    return want


fit9.measured, fit9.wanted = measured, wanted
if __name__ == "__main__":
    import re
    text = open(S + "/tools_real/fit9.py").read(); main = text.split('if __name__ == "__main__":\n')[1]; exec(compile("if 1:\n" + main, "fit9 main", "exec"), {**vars(fit9), "__name__": "main"})
