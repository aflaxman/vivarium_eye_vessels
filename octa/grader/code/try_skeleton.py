"""Which way of finding the centre lines of a picture gives lines that hang together as traced lines do? Training pictures 01, 07, 13 of
ROSE-1 superficial; numbers only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
import gpaths as g, grader as gr, fit_rules as F

E = np.ones((3, 3), bool)
samples = F.load("rose1_svc", "train")
def stats(name, m, thin, valid):
    m = m & valid
    lab, n = ndi.label(m, structure=E)
    sizes = np.bincount(lab.ravel())[1:]
    print(f"   {name:42s}: {int(m.sum()):6d} px, {n:5d} lines, in lines of 30 px and more {sizes[sizes >= 30].sum() / max(sizes.sum(), 1):.2f}; graders' lines within 1 px {gr.found_share(thin, m, 1):.3f}, 2 px {gr.found_share(thin, m, 2):.3f}; "
          f"of it within 2 px of a graders' line {gr.found_share(m, thin, 2):.3f}")
for idx in (0, 6, 12):
    s = samples[idx]
    img = 255.0 * s.image.astype(float); valid = s.valid; thin = s.centre & valid
    sd = img[valid].std()
    print(s.sid)
    f = gr.front(img, valid)
    stats("front() as it is (maxima across, k0 0.10)", f.skeleton, thin, valid)
    for sigma in (1.0, 1.3):
        h = gr.ms.hessian(img, sigma)
        for k0 in (0.05, 0.10, 0.15, 0.20):
            ribbon = (h["low"] < -k0 * sd / sigma**2 * 1.0) & valid
            stats(f"ribbon: low < -{k0} SD, sigma {sigma}; skeleton", skeletonize(ribbon), thin, valid)
