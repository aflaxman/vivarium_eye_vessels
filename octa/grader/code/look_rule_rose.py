"""A look at the superficial rule on one ROSE-1 training picture. Written under restricted/grader/ ONLY."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import gpaths as g, grader as gr, rules as R, fit_rules as F

p = dict(Z_HI=1.375, Z_LO=1.25, L_THICK=0, S_THIN=1.125, L_THIN=4)
pictures = F.svc_pictures("train")
samples = F.load("rose1_svc", "train")
idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
d, s = pictures[idx], samples[idx]
f = d["f"]
pick = R.pick_thick(f, p)
cap = R.pick_capillaries(f, p, pick)
lines = gr.centre_lines(f, pick | cap)
E = np.ones((3, 3), bool)
for name, m in (("candidate skeleton", f.skeleton), ("rule lines", lines), ("rule lines, 1 px gaps closed", ndi.binary_closing(lines, structure=E)), ("graders' lines", d["thin"]), ("thick picked centre", gr.marked_pixels(f, pick))):
    lab, n = ndi.label(m, structure=E)
    sizes = np.bincount(lab.ravel())[1:]
    print(f"{name}: {int(m.sum())} px in {n} connected lines; median {np.median(sizes):.0f} px, share of the pixels in lines of 30 px and more {sizes[sizes >= 30].sum() / max(sizes.sum(), 1):.2f}")
print("junction pixels", int(f.junction.sum()), "paths", len(f.paths), "pieces", f.n)
k = 4
def up(a):
    return np.kron(a, np.ones((k, k), dtype=a.dtype))
img = np.round(255 * s.image).astype(np.uint8)
a = np.stack([up(img)] * 3, -1)
b = np.zeros((304, 304, 3), np.uint8)
b[f.skeleton] = (70, 70, 70)
b[gr.marked_pixels(f, cap)] = (255, 80, 80)
b[gr.marked_pixels(f, pick)] = (80, 140, 255)
c = np.zeros((304, 304, 3), np.uint8)
c[d["thick"]] = (90, 90, 90)
c[d["thin"]] = (255, 255, 255)
b = np.stack([up(b[..., i]) for i in range(3)], -1); c = np.stack([up(c[..., i]) for i in range(3)], -1)
crop = slice(0, 150 * k)
Image.fromarray(np.concatenate([a[crop, crop], b[crop, crop], c[crop, crop]], axis=1)).save(g.RESTRICTED / f"look_rule_svc_{s.sid}.png")
print("written under restricted/grader/")
