"""The camera's display and noise by the patch distance, on saved raw signals of three eyes.

    python tune_camera.py SETTINGS_NAME TRIES SEED PART OF
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from display_lab import shown  # noqa: E402
from swd import Prints  # noqa: E402

name, tries, seed, part, of = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
EYES = ("6001", "2002", "2005")
raw = {
    (e, b): np.load(HERE / "mine" / "raw" / f"{name}_{e}" / f"b{b}__linear__s0.npz")["superficial"].astype(float)
    for e in EYES for b in (76, 86, 96)
}
prints = Prints()


def value(rule: dict) -> tuple[float, list[float]]:
    rows = [prints.of_picture(shown(raw[(e, rule["beam"])], rule, seed=5 + k)) for k, e in enumerate(EYES)]
    mean = np.mean(rows, axis=0)
    return float(mean.mean()), [round(float(v), 2) for v in mean]


START = {"form": "before", "a": 0.60, "s": 19.5, "white": 0.48, "mean": 0.05, "sd": 0.036, "corr": (0.7, 0.9), "smooth": 0.62, "c": 0.0,
         "floor": 0.0, "beam": 96}
rng = np.random.default_rng(seed * 100 + part)
best, best_rule = value(START)[0], START
print(json.dumps({"value": best, "rule": START, "start": True}), flush=True)
for k in range(tries):
    if k < tries // 3:
        rule = {**START, "a": rng.uniform(0.45, 0.75), "s": rng.uniform(14, 30), "white": rng.uniform(0.36, 0.62), "mean": rng.uniform(0.02, 0.09),
                "sd": rng.uniform(0.015, 0.06), "corr": (rng.uniform(0.4, 1.1),) * 2, "smooth": rng.uniform(0.2, 0.8),
                "beam": int(rng.choice([76, 86, 96])), "form": str(rng.choice(["before", "after"]))}
    else:
        rule = dict(best_rule)
        for key, low, top, step in (("a", 0.4, 0.8, 0.03), ("s", 12, 34, 1.5), ("white", 0.34, 0.65, 0.03), ("mean", 0.0, 0.1, 0.008),
                                    ("sd", 0.01, 0.07, 0.005), ("smooth", 0.0, 0.9, 0.06)):
            if rng.random() < 0.5:
                rule[key] = float(np.clip(rule[key] + step * rng.standard_normal(), low, top))
        if rng.random() < 0.3:
            rule["corr"] = (float(np.clip(rule["corr"][0] + 0.08 * rng.standard_normal(), 0.35, 1.2)),) * 2
        if rng.random() < 0.15:
            rule["beam"] = int(rng.choice([76, 86, 96]))
    v, parts = value(rule)
    if v < best:
        best, best_rule = v, rule
        print(json.dumps({"value": round(v, 3), "parts": parts, "rule": rule}), flush=True)
