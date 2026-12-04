"""Build the 3 mm field at the fovea of one eye with the study's copy of the bed generator (octa/macula/engine/
bed_proto, only read) on the trees of a variant that code/octa_eye.py kept. The study's build_field.py with
this experiment's folders.

    py.sh code/octa_field.py VARIANT SEED PREFIX
"""
import json
import resource
import sys
import time
from pathlib import Path

from common import STUDY, WORK

variant, seed, prefix = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
cache = WORK / "octa" / "eyes" / variant
assert (cache / f"eye{seed}.pkl").exists()
sys.path.insert(0, str(STUDY / "bed_proto"))
import grow as bed_grow  # noqa: E402  (the bed generator's grow.py: bed_proto comes first on the path)

assert "bed_proto" in bed_grow.__file__, bed_grow.__file__
bed_grow.CACHE = cache
import assemble as A  # noqa: E402

prefix.parent.mkdir(parents=True, exist_ok=True)
start = time.time()
A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=prefix)
record = dict(variant=variant, seed=seed, seconds=round(time.time() - start, 1), peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))
Path(f"{prefix}.build.json").write_text(json.dumps(record) + "\n")
print(record, flush=True)
