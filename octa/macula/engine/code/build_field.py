"""Build one field of one eye with the study's copy of the bed generator (engine/bed_proto) on the trees of a
variant of the growth engine.

    py.sh code/build_field.py VARIANT SEED CX CY SIDE PREFIX

The eye is read from work/eyes/VARIANT/eye<seed>.pkl (written by code/scan.py --keep with the copy of the
engine): the bed generator's cache of grown eyes (grow.CACHE) is pointed there in this process, so the beds are
laid on the trees of the variant and nothing is grown here. The harness's build_field.py does the same with
its own cache; this is that script with the cache as an argument. Writes PREFIX.build.json.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
variant, seed, cx, cy, side, prefix = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), Path(sys.argv[6])
cache = HERE / "work" / "eyes" / variant
assert (cache / f"eye{seed}.pkl").exists(), f"no kept eye {seed} of {variant}: run code/scan.py variants/{variant}.json --keep --seeds {seed}"
sys.path.insert(0, str(HERE / "bed_proto"))
import grow  # noqa: E402

grow.CACHE = cache
import assemble as A  # noqa: E402

prefix.parent.mkdir(parents=True, exist_ok=True)
start = time.time()
A.make(seed, (cx, cy), side, 0.4, prefix=prefix)
record = {"variant": variant, "seed": seed, "centre": [cx, cy], "side": side, "seconds_make": round(time.time() - start, 1), "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)}
Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
print(json.dumps(record))
