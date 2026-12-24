"""Numbers of deep pictures against the prints, by group: python deep_score.py NAME=PICTURE ...   (rms in spreads of the prints)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import numbers
from deep_fit import rms, targets
from deep_ring import ring
import numpy as np
from PIL import Image
m, sd, groups = targets(); print(f"{'':16s} mean " + " ".join(g[:8].rjust(8) for g in groups))
for a in sys.argv[1:]:
    n, path = a.split("=", 1); pic = np.asarray(Image.open(path).convert("L")); v = numbers(pic, path); v["ring"] = ring(pic); z = {g: rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups}; print(f"{n:16s} {np.mean(list(z.values())):4.2f} " + " ".join(f"{z[g]:8.2f}" for g in groups), "| whorls", np.round(v["whorls"][:3], 2))
