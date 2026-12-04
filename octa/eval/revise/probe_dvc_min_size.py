"""Probe, training images only: do the two filter rows of ROSE-1 deep, which end at the largest component size of the
grid (40 px), gain from larger sizes? The parameters and the cut of the joint search are kept; only the smallest
component is varied, on the ten training images of the search. No test image is read. Writes nothing."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import datasets, filters, paths

for test in sys.argv[1:] or ["rose1_dvc"]:
    info = datasets.INFO[test]
    train = filters.search_images(info, datasets.load(test, "train"))
    for method in ("adaptive_threshold", "vesselness"):
        rec = json.loads((paths.RUNS / f"filter__{test}__{method}.json").read_text())
        make_map = filters.METHODS[method][2]
        params = {k: (tuple(v) if isinstance(v, list) else v) for k, v in rec["params"].items()}
        maps = [make_map(filters._prep(s), **params) > rec["cut"] for s in train]
        sizes = (0, 3, 6, 10, 20, 40, 80, 160, 320, 640)
        scores = np.mean([filters._primary_by_min_size(m, s, info, sizes) for m, s in zip(maps, train)], axis=0)
        print(test, method, "training score by smallest component:", ", ".join(f"{z} px {v:.3f}" for z, v in zip(sizes, scores)), "| record:", rec["min_size"], f"{rec['train_score']:.3f}")
