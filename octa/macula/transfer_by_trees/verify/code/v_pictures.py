"""The picture row again: (1) the builder's table from its 72 per-picture results, by my own arithmetic; (2) twelve
pictures measured again by the macula harness's measure_picture (my four eyes, three kinds of trees, from the files of my
rebuild) and held against the builder's per-picture results.

    octa/macula/harness/py.sh verify/code/v_pictures.py  ->  verify/work/v_pictures.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
STAGE = SCRATCH / "octa/macula/transfer_by_trees"
PICT = STAGE / "build" / "work" / "pictures"
ROOTS = ("U", "S", "Bs")
KEYS = {"bright lines 0.50, circle 1.2 mm": ("mycount", "T 0.50", "1.20"), "bright lines 0.50, circle 0.8 mm": ("mycount", "T 0.50", "0.80"), "bright lines 0.60, circle 1.2 mm": ("mycount", "T 0.60", "1.20"),
        "spokes (thin-twigs counter), circle 1.2 mm": ("mycount", "spokes", "1.20"), "closed share at 15 mm/mm2": ("rows", "closed share at the cut that leaves 15 mm/mm2 of line"),
        "length of line at 0.5 W": ("rows", "length of line at 0.5 W (mm/mm2)")}


def value(result: dict, key: tuple):  # noqa: ANN201
    v = result
    for k in key:
        v = v.get(k) if isinstance(v, dict) else None
        if v is None:
            return None
    return float(v)


def main() -> None:
    out: dict = {"table": {}, "measured_again": {}}
    res = {(root, seed): json.loads((PICT / f"{root}_{seed}.json").read_text()) for root in ROOTS for seed in range(6501, 6525)}
    for name, key in KEYS.items():
        M = {root: np.array([value(res[(root, seed)], key) for seed in range(6501, 6525)], float) for root in ROOTS}
        row = {root: [float(np.nanmean(M[root])), float(np.nanstd(M[root], ddof=1))] for root in ROOTS}
        for ch in ("S", "Bs"):
            d = M[ch] - M["U"]
            row[f"{ch}_minus_U"] = [float(np.nanmean(d)), float(np.nanstd(d, ddof=1)), int((d < 0).sum()), int((d > 0).sum())]
        out["table"][name] = row
        print(name, {k: [round(x, 3) for x in v] for k, v in row.items()})
    sys.path.insert(0, str(SCRATCH / "octa/macula/harness"))
    import mh_pictures as MP

    worst = 0.0
    for seed in (6509, 6514, 6519, 6524):
        for root in ROOTS:
            img = np.asarray(Image.open(STAGE / "verify/work/rebuild/sets" / root / "g1_units_svc" / "images" / f"e{seed}_a0.png").convert("L"))
            if seed % 2 == 0:
                img = np.ascontiguousarray(img[:, ::-1])
            mine = MP.measure_picture(img, "angiovue_3mm")
            row = {}
            for name, key in KEYS.items():
                a, b = value(mine, key), value(res[(root, seed)], key)
                row[name] = [a, b]
                if a is not None and b is not None:
                    worst = max(worst, abs(a - b))
            out["measured_again"][f"{root}_{seed}"] = row
    out["largest_difference_of_twelve_pictures_measured_again"] = worst
    print("twelve pictures measured again: largest difference to the builder's results", worst)
    (STAGE / "verify" / "work" / "v_pictures.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
