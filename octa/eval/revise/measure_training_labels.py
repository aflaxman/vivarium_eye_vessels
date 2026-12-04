"""Label statistics of the real TRAINING parts (no validation or test image is read): the targets of the null set."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import datasets, metrics

out = {}
g = datasets.load("giarratano", "train")
out["all (Giarratano, mask)"] = float(np.mean([s.target.mean() for s in g]))
out["all: skeleton pixels per pixel"] = float(np.mean([metrics.skeleton(s.target).mean() for s in g]))
o = datasets.load("octa500_3m", "train")
out["large (OCTA-500, mask)"] = float(np.mean([s.target.mean() for s in o]))
out["large: skeleton pixels per pixel"] = float(np.mean([metrics.skeleton(s.target).mean() for s in o]))
r = datasets.load("rose1_svc", "train")
out["thick or thin (ROSE-1 superficial gt)"] = float(np.mean([s.target.mean() for s in r]))
out["thin (ROSE-1 superficial thin_gt)"] = float(np.mean([s.centre.mean() for s in r]))
t = datasets.load("rose1_svc_thick", "train")
out["thick (ROSE-1 superficial thick_gt)"] = float(np.mean([s.target.mean() for s in t]))
out["thick: skeleton pixels per pixel"] = float(np.mean([metrics.skeleton(s.target).mean() for s in t]))
out["thin inside thick, share of thin"] = float(np.sum([(a.centre & b.target).sum() for a, b in zip(r, t)]) / np.sum([a.centre.sum() for a in r]))
d = datasets.load("rose1_dvc", "train")
out["thin grown by one pixel (ROSE-1 deep)"] = float(np.mean([s.target.mean() for s in d]))
out["n"] = {"giarratano": len(g), "octa500_3m": len(o), "rose1": len(r)}
print(json.dumps(out, indent=1))
