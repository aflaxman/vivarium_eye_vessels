"""X13: the ceiling of the Triton display. Real OCTAGON pictures against the chain's (ceiling at 240, then JPEG 75).
Run with python -I."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import chain as ch

import realdata as rd


def stats(imgs):
    a = np.concatenate([i.ravel() for i in imgs])
    return {"pictures": len(imgs), "max": float(a.max()), "p99": float(np.percentile(a, 99)), "p99.9": float(np.percentile(a, 99.9)), "share_above_241": float((a > 241).mean()), "share_above_245": float((a > 245).mean()), "share_238_to_241": float(((a >= 238) & (a <= 241)).mean()), "median_of_picture_maxima": float(np.median([i.max() for i in imgs]))}


for device in ("triton_3mm", "triton_6mm"):
    for slab in ("superficial", "deep"):
        real = [rd.read_grey(item["slabs"][slab]) for item in rd.scans(device) if slab in item["slabs"]]
        print("real ", device, slab, {k: round(v, 5) for k, v in stats(real).items()})
        files = sorted((HERE.parent / "x10").glob(f"{device}__units_*__s*__{slab}.png")) + sorted((HERE.parent / "x4").glob(f"{device}__*__s*__{slab}.png"))
        files = [f for f in files if "_alt" not in f.name and "_pr" not in f.name]
        if files:
            print("chain", device, slab, {k: round(v, 5) for k, v in stats([ch.read_grey(f).astype(np.float32) for f in files]).items()})
