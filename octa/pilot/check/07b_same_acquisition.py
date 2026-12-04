"""Check 1, third part: is the deep picture named e<seed>_a<k> from the same acquisition as the
superficial picture of that name? (A deep label is stored with the deep picture of its name; the
superficial and deep pictures of one acquisition share what the scan did to whole lines.)

    /opt/vev/bin/python -I -B 07b_same_acquisition.py

Per eye and slab: the profile of row means and of column means of each of the four pictures, each minus
its running median over 9 lines, and minus the mean of the four acquisitions (what is left is what one
acquisition did to its scan lines, not the anatomy). The superficial profile of acquisition k is
correlated with the deep profiles of all four acquisitions; right when the deep picture of the same
name correlates best. By chance: one in four. Writes out/same_acquisition.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import checklib as cl  # noqa: E402


def profile(picture: np.ndarray) -> np.ndarray:
    rows, columns = picture.mean(axis=1), picture.mean(axis=0)
    return np.concatenate([rows - ndimage.median_filter(rows, 9, mode="nearest"), columns - ndimage.median_filter(columns, 9, mode="nearest")])


result = {}
for name in cl.set_names():
    if not name.endswith("_dvc"):
        continue
    sibling = name[:-3] + "svc"
    right = total = undecided = 0
    for seed in cl.SEEDS:
        deep = np.array([profile(cl.image(name, f"e{seed}_a{a}")) for a in range(4)])
        sup = np.array([profile(cl.image(sibling, f"e{seed}_a{a}")) for a in range(4)])
        deep -= deep.mean(axis=0)
        sup -= sup.mean(axis=0)
        for a in range(4):
            if sup[a].std() < 1e-9:
                undecided += 1
                continue
            scores = [float(np.corrcoef(sup[a], deep[b])[0, 1]) if deep[b].std() > 1e-9 else -2.0 for b in range(4)]
            if max(scores) <= -2.0:
                undecided += 1
                continue
            total += 1
            right += int(int(np.argmax(scores)) == a)
    result[name] = dict(right=right, decided=total, undecided=undecided)
    print(f"{name:26s} the deep picture of the same name fits best in {right} of {total} (by chance {total / 4:.0f}); undecided {undecided}", flush=True)
cl.write_json(cl.OUT / "same_acquisition.json", result)
