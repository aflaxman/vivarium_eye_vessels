"""Quick look at real images at native resolution (x2 nearest)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

data = Path(sys.argv[1]); out = Path(sys.argv[2])
def load(p):
    im = Image.open(p)
    a = np.asarray(im.convert("L"))
    return a
items = []
oct_dir = data / "octagon/unpacked/OCTAGON2.0/health_labeled/20-29/1/ojo derecho"
items += [("octagon 3 sup", oct_dir / "angio3superf.tif"), ("octagon 3 deep", oct_dir / "angio3prof.tif")]
ar = data / "aroma/unpacked/AROMA_test/<name of a scan removed>"
for key in ["sn0000_SuperficialAngioEnface__", "sn0000_DeepAngioEnfaceProjectionRemoved__", "sn0000_RetinaAngioEnface__", "sn0000_SuperficialStructuralEnface__", "sn0000_Deep_DecorrStructuralEnface__", "sn0000_RetinaStructuralEnface__"]:
    p = [q for q in sorted(ar.iterdir()) if key in q.name]
    items.append(("aroma " + key[7:-2], p[0]))
card = sorted((data / "cardiff_menstrual_octa/unpacked").rglob("*.jpg"))
items.append(("cardiff", card[0]))
for name, p in items:
    a = load(p)
    print(name, p.name[-50:], a.shape, a.dtype, "min", a.min(), "max", a.max(), "mean %.1f" % a.mean(), "p1,50,99", np.percentile(a, [1, 50, 99]), "frac0 %.3f frac255 %.3f" % ((a == 0).mean(), (a == 255).mean()))
    Image.fromarray(a).resize((a.shape[1] * 2, a.shape[0] * 2), Image.NEAREST).save(out / ("look_" + name.replace(" ", "_") + ".png"))
