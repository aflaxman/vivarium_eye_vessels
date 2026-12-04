"""Probe: the joint search of code/filters.py on Giarratano against the checker's joint search and the stored two-step rows. Writes nothing."""
import json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import datasets, filters, paths

checker = json.loads((paths.EVAL / "check" / "out" / "filters_joint_search.json").read_text())
for test in sys.argv[1:] or ["giarratano"]:
    info = datasets.INFO[test]
    tr, te = datasets.load(test, "train"), datasets.load(test, "test")
    for method in ("adaptive_threshold", "vesselness"):
        t0 = time.perf_counter()
        rec = filters.run(method, info, tr, te)
        dice = float(np.mean([r["dice"] for r in rec["per_image"]]))
        c = checker[f"{test}/{method}"]["joint"]
        old = json.loads((paths.RUNS / f"filter__{test}__{method}.json").read_text())
        print(f"{test}/{method}: joint here: {rec['params']} cut {rec['cut']} min {rec['min_size']} train {rec['train_score']:.6f} test Dice {dice:.6f} ({time.perf_counter() - t0:.0f} s)")
        print(f"    checker's joint: {c['params']} cut {c['cut']} min {c['min_size']} train {c['train_score']:.6f} test Dice {c['test_dice']:.6f}")
        print(f"    stored two-step row: {old['params']} cut {old['cut']} min {old['min_size']} train {old['train_score']:.6f} test Dice {old['summary']['dice']['mean']:.6f}", flush=True)
