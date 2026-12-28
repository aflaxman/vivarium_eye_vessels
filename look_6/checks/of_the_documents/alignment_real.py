"""alignment_real.py: the same measure on the four published deep pictures, in the variants that the text allows (blocks of 0.15 mm, 11 mm of line per mm2)."""
import sys, warnings
from pathlib import Path
import numpy as np
from PIL import Image
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from vivarium_eye_vessels.vnv import octa_continuity as oc, octa_measures as om
def read(picture, um, length=11.0, block=150.0, whole=False):
    valid = om.valid_mask(None, picture.shape); region = valid if whole else oc.parafovea(picture, um, valid); w = oc.white(picture)
    crest = oc.crests(picture, um, region, w); s = oc.strands(crest["crest"], crest["brightness"]); units = oc.strand_image(s, picture.shape)
    cut, _ = oc.cut_for_length(crest, w, region, um, units, length)
    return [round(oc.alignment(crest, oc.line_set(crest, cut * w, region, um, units=u), um, block).get("alignment_between", np.nan), 3) for u in (units, None)]
for whole in (False, True):
    all_ = []
    for name in ("sacconi", "singer", "terheyden", "zheng"):
        im = Image.open(f"SCRATCH/real/deep/{name}.png").convert("L"); a = np.asarray(im, float)
        said = {n: read(np.asarray(im.resize((n, n), Image.LANCZOS), float) if n else a, 3000.0 / (n or a.shape[0]), whole=whole) for n in (0, 300, 512)}
        all_.append([v for n in said for v in said[n]]); print(whole, name, a.shape, said)
    print(whole, "means", np.round(np.mean(all_, axis=0), 3))
