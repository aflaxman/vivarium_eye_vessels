"""How consistently did the one rater of the Giarratano set label the same pixels twice?

Run with python -I. Neighbouring regions of one scan share a row or a column of image pixels
(identical grey values), and each region was labelled on its own. The two labels of each shared
line are compared: Dice and Cohen's kappa, pooled over all shared lines and per split side.
These pixels lie on the border of both regions, where a rater sees the least context, so the
agreement is a lower bound of what the rater would reach inside a region.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import paths  # noqa: E402
from PIL import Image  # noqa: E402

im = {i: np.asarray(Image.open(paths.GIARRATANO / "original_images" / f"{i}.tif")).astype(int) for i in range(1, 56)}
lab = {i: np.asarray(Image.open(paths.GIARRATANO / "segmented_images" / f"{i}.png")).astype(bool) for i in range(1, 56)}
pairs = []
for a in im:
    for b in im:
        if a == b:
            continue
        if np.array_equal(im[a][-1, :], im[b][0, :]):
            pairs.append((a, b, lab[a][-1, :], lab[b][0, :]))
        if np.array_equal(im[a][:, -1], im[b][:, 0]):
            pairs.append((a, b, lab[a][:, -1], lab[b][:, 0]))


def agreement(sel: list) -> dict:
    u = np.concatenate([p[2] for p in sel])
    v = np.concatenate([p[3] for p in sel])
    po = float((u == v).mean())
    pe = float(u.mean() * v.mean() + (1 - u.mean()) * (1 - v.mean()))
    per_line = [2.0 * (p[2] & p[3]).sum() / max(p[2].sum() + p[3].sum(), 1) for p in sel]
    return {
        "lines": len(sel), "pixels": int(u.size), "fraction_first": float(u.mean()), "fraction_second": float(v.mean()),
        "pixel_agreement": po, "kappa": (po - pe) / (1 - pe), "dice_pooled": float(2.0 * (u & v).sum() / (u.sum() + v.sum())),
        "dice_per_line_mean": float(np.mean(per_line)), "dice_per_line_sd": float(np.std(per_line, ddof=1)),
    }


test_ids = {int(i) for i in datasets.SPLITS["giarratano"]["test"]}
out = {
    "all": agreement(pairs),
    "training_side": agreement([p for p in pairs if p[0] not in test_ids]),
    "test_side": agreement([p for p in pairs if p[0] in test_ids]),
    "interior_fraction_all_55": float(np.mean([m.mean() for m in lab.values()])),
}
(paths.EVAL / "giarratano_shared_lines.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
