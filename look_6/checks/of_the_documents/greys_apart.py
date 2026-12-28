"""greys_apart.py : the standard deviation of the mean grey of the tissue over the published pictures and over the final scans."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, "SCRATCH/tools/tiles")
from greys2 import outside
S = Path("SCRATCH")
def grey(p):
    im = np.asarray(Image.open(p).convert("L"))
    if im.shape != (300, 300):
        im = np.asarray(Image.open(p).convert("L").resize((300, 300), Image.LANCZOS))
    o = outside(im)
    return im[o].mean(), im.mean(), im[~o].mean()
for slab, suffix in (("up", ""), ("deep", "_deep")):
    real = {n: grey(S / "real" / slab / f"{n}.png") for n in ("sacconi", "singer", "terheyden", "zheng")}
    v = np.array([r[0] for r in real.values()])
    print(slab, "published", {k: round(float(a[0]), 1) for k, a in real.items()}, "sd", round(v.std(ddof=1), 2), "without the brightest", round(np.sort(v)[:-1].std(ddof=1), 2), "| sd ddof0", round(v.std(), 2), round(np.sort(v)[:-1].std(), 2))
    for name, folder, eyes in (("final", "/dev/shm/d/final", (400, 403, 406, 407, 416, 417, 423, 424, 431)), ("tables", "/dev/shm/d/out/N9_W3", (355, 357, 369, 377, 382, 384, 387, 393, 399))):
        got = []
        for e in eyes:
            f = [p for p in Path(folder).glob(f"*{e}{suffix}.png")]
            if len(f) != 1:
                print(name, e, f); continue
            got.append(grey(f[0])[0])
        got = np.array(got)
        print("   ", name, len(got), np.round(got, 1), "mean", round(got.mean(), 1), "sd", round(got.std(ddof=1), 2), "ddof0", round(got.std(), 2))
