import sys, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import measure_graders as mg
import grader as gr
for name in ("giarratano", "rose1_svc", "rose1_dvc"):
    tot = nan = wide = widenan = 0.0
    for s in mg.load_train(name):
        f = mg.front_of(name, s)
        w = f.piece_n.astype(float)
        bad = ~np.isfinite(f.peak)
        tot += w.sum(); nan += w[bad].sum(); wide += w[f.wide].sum(); widenan += w[f.wide & bad].sum()
    print(f"{name}: share of candidate length without a profile measure {nan / tot:.4f}; wide share {wide / tot:.4f}; of wide without {widenan / max(wide, 1):.4f}")
