"""Seconds that the closing stage adds to the growth of an eye: the same eye grown with and without it, in turn,
in one process (so that the load of the machine falls on both alike).

    py.sh code/time_stage.py VARIANT SEED [SEED ...]
"""
import json
import sys
import time
from pathlib import Path

from vivarium_eye_vessels.retina import plexus

HERE = Path(__file__).resolve().parent.parent
variant = json.loads((HERE / "variants" / f"{sys.argv[1]}.json").read_text())["plexus"]
rows = []
for seed in [int(a) for a in sys.argv[2:]]:
    times = {}
    for label, params in (("unchanged", None), ("variant", variant), ("unchanged again", None), ("variant again", variant)):
        start = time.process_time()
        state = plexus.run(seed, params)
        times[label] = time.process_time() - start
    rows.append(times)
    print(seed, {k: round(v, 2) for k, v in times.items()}, "steps", state["step"], flush=True)
base = sum(r["unchanged"] + r["unchanged again"] for r in rows) / (2 * len(rows))
var = sum(r["variant"] + r["variant again"] for r in rows) / (2 * len(rows))
print(f"processor seconds per eye: unchanged {base:.2f}, variant {var:.2f}, difference {var - base:+.2f} ({(var / base - 1) * 100:+.1f} %)")
