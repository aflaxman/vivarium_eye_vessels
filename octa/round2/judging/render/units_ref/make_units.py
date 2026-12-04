"""Networks of round 1's prototype "units" (an unchanged copy of its files in proto/) for the eyes on which
the floor and the loss of the renderer are set: 3 mm at the fovea, margin 0.6 mm, on the pinned engine.

    python make_units.py SEED [SEED ...]        -> networks/SEED_fovea3mm*
"""
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "proto"))
import assemble as A  # noqa: E402

for seed in (int(s) for s in sys.argv[1:]):
    prefix = HERE / "networks" / f"{seed}_fovea3mm"
    if Path(f"{prefix}_segments.parquet").exists():
        continue
    start = time.time()
    res = A.make(seed, (0.0, 0.0), 3.0, 0.6, prefix=prefix)
    print(json.dumps(dict(seed=seed, segments=int(len(res["segments"])), seconds=round(time.time() - start, 1), unsolved_units=len(res["meta"].get("unsolved_units", [])), peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0))), flush=True)
