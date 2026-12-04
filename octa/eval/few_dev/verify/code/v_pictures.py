"""Independent check: is a picture of a simulated set a real picture? No PyTorch. Numbers only are kept.

Every picture of the sets the 16 starts were trained on (304 x 304) is correlated, pixel for pixel, with every real
picture of the same size that this experiment trains on or scores (ROSE-1 superficial and deep, train folder 01 to 30;
OCTA-500 10301 to 10450). A copy would give a correlation near 1. Giarratano's regions are 91 px and are not compared.
Under my watch: no test file can be opened.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402
import v_machine as m  # noqa: E402

watch = m.Watch(refuse=True)


def grey(p: Path) -> np.ndarray:
    a = np.asarray(Image.open(p).convert("L"), dtype=np.float32)
    return a


def unit(stack: np.ndarray) -> np.ndarray:
    x = stack.reshape(len(stack), -1).astype(np.float64)
    x -= x.mean(axis=1, keepdims=True)
    x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-12
    return x


real = {}
for slab, test in (("SVC", "rose1_svc"), ("DVC", "rose1_dvc")):
    for part in ("train", "val"):
        real[f"{test} {part}"] = np.stack([grey(m.ROSE1 / slab / "train" / "img" / f"{n}.tif") for n in c.FILE_NUMBERS[test][part]])
for part in ("train", "val"):
    real[f"octa500_3m {part}"] = np.stack([grey(m.OCTA500 / "OCTA500_3M" / part / "image" / f"{n}.bmp") for n in c.FILE_NUMBERS["octa500_3m"][part]])
sets = {"r2_units_all_svc": c.OCTA / "round2/judging/sets/r2_units_all_svc", "r2_sprouts_all_svc": c.OCTA / "round2/judging/sets/r2_sprouts_all_svc",
        "r2_units_all_inner": c.OCTA / "round2/judging/sets/r2_units_all_inner", "r2_units_all_dvc": c.OCTA / "round2/judging/sets/r2_units_all_dvc",
        "g1_units_svc": c.OCTA / "grader/sets/g1_units_svc", "g1_sprouts_svc": c.OCTA / "grader/sets/g1_sprouts_svc", "g1s_units_svc": c.OCTA / "grader/sets/g1s_units_svc",
        "g1lumen_units_inner": c.OCTA / "grader/sets/g1lumen_units_inner", "g1_units_inner": c.OCTA / "grader/sets/g1_units_inner", "g1_units_dvc": c.OCTA / "grader/sets/g1_units_dvc",
        "kreitner2024": c.EVAL / "simsets/kreitner2024", "null_curves": c.EVAL / "simsets/null_curves"}
out = {}
ur = {k: unit(v) for k, v in real.items()}
for name, folder in sets.items():
    files = sorted((folder / "images").glob("*.png"))
    stack = [grey(p) for p in files]
    shapes = {a.shape for a in stack}
    row = {"pictures": len(files), "shapes": sorted(str(s) for s in shapes)}
    if shapes == {(304, 304)}:
        us = unit(np.stack(stack))
        for k, u in ur.items():
            row[k] = round(float(np.abs(us @ u.T).max()), 3)
    out[name] = row
    print(f"{name:22s} {row['pictures']:4d} pictures {row['shapes']}  largest |correlation| with a real picture: " + ", ".join(f"{k} {v}" for k, v in row.items() if k not in ("pictures", "shapes")))
# the level between real pictures themselves, for scale
for a, b in (("rose1_svc train", "rose1_svc val"), ("rose1_dvc train", "rose1_dvc val"), ("octa500_3m train", "octa500_3m val"), ("rose1_svc val", "rose1_dvc val")):
    v = float(np.abs(ur[a] @ ur[b].T).max()) if a.split()[0] != b.split()[0] or a != b else 0.0
    print(f"for scale, real against real: {a} x {b}: {v:.3f}")
    out[f"real {a} x {b}"] = round(v, 3)
out["watch"] = watch.report()
(c.OUT / "pictures.json").write_text(json.dumps(out, indent=1))
print("watch:", watch.report()["opened"], "refused:", watch.report()["refused"])
