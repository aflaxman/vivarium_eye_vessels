"""The targets of the null set against the label fractions of the real parts, read with my own loader (numbers only)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import own_filter_search as own  # noqa: E402

TARGETS = {"all": 0.434, "large": 0.066, "thick": 0.156, "thin": 0.082}  # typed from code/make_null_set.py
out = {}
for part in ("train", "val", "test"):
    g = own.load("giarratano", part)
    o = own.load("octa500_3m", part)
    folder = own.ROSE1 / "SVC" / ("test" if part == "test" else "train")
    ids = own.SPLIT["rose1"][part]
    thick = [own.mask(folder / "thick_gt" / f"{i}.tif").mean() for i in ids]
    thin = [own.mask(folder / "thin_gt" / f"{i}.tif").mean() for i in ids]
    out[part] = {"all": float(np.mean([s["target"].mean() for s in g])), "large": float(np.mean([s["target"].mean() for s in o])), "thick": float(np.mean(thick)), "thin": float(np.mean(thin))}
    print(part, {k: round(v, 4) for k, v in out[part].items()})
print("targets of the null set:", TARGETS)
print("targets equal the TRAINING fractions to three digits:", all(abs(TARGETS[k] - out["train"][k]) < 0.0005 for k in TARGETS))
print("nearer to the training part than to the test part:", {k: abs(TARGETS[k] - out["train"][k]) < abs(TARGETS[k] - out["test"][k]) for k in TARGETS})
(HERE / "out" / "real_label_fractions.json").write_text(json.dumps({"targets": TARGETS, "measured": out}, indent=1))
