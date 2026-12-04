"""A third form for thick, by the same cost (training part only): no choice of centre lines at all, the bright pixels that hang
together with very bright ones (hysteresis on the smoothed picture in SDs), small groups dropped. -> out/fit_svc_pixels.json"""
import itertools, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
import gpaths as g
import fit_rules as F

pictures = F.svc_pictures("train")
samples = F.load("rose1_svc", "train")
graders = F.mean_rows([F.pixel_terms(d["thick"], d["thick"], d["valid"]) for d in pictures])
EIGHT = np.ones((3, 3), bool)
start = time.time()
rows = []
for sigma in (0.7, 1.0):
    zs = [(ndi.gaussian_filter(255.0 * s.image.astype(float), sigma) - d["f"].mean) / d["f"].sd for d, s in zip(pictures, samples)]
    for hi, lo, least in itertools.product((1.0, 1.5, 2.0, 2.5), (0.3, 0.5, 0.7, 0.9), (0, 30, 80)):
        if lo > hi:
            continue
        per = []
        for d, z in zip(pictures, zs):
            weak = (z >= lo) & d["valid"]
            lab, n = ndi.label(weak, structure=EIGHT)
            keep = np.zeros(n + 1, bool)
            keep[np.unique(lab[(z >= hi) & weak])] = True
            if least:
                keep &= np.bincount(lab.ravel(), minlength=n + 1) >= least
            keep[0] = False
            per.append(F.pixel_terms(keep[lab], d["thick"], d["valid"]))
        m = F.mean_rows(per)
        c = F.cost_of(m, graders, True)
        rows.append(dict(sigma=sigma, hi=hi, lo=lo, least=least, cost=c["miss"] + c["fraction"] + c["width"], miss=c["miss"], fraction=c["fraction"], width=c["width"], found=m["found"], precision=m["precision"], F=m["F"], dice=m["dice"]))
rows.sort(key=lambda r: r["cost"])
(g.OUT / "fit_svc_pixels.json").write_text(json.dumps(rows, indent=1))
print(f"{time.time() - start:.0f} s")
for r in rows[:6]:
    print("  ", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
print("   best Dice:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in max(rows, key=lambda r: r["dice"]).items()})
