"""Build the 3 mm field at the fovea of one eye with the bed generator of the study (the snapshot
octa/macula/bed_proto_snapshot, only read) on the trees of a variant that code/octa_eye.py kept.

    pyk.sh code/octa_field.py base|best SEED PREFIX
"""
import json
import resource
import sys
import time
from pathlib import Path

from common import S, WORK

variant, seed, prefix = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
cache = WORK / "octa" / "eyes" / variant
assert (cache / f"eye{seed}.pkl").exists()
sys.path.insert(0, str(S / "octa/macula/bed_proto_snapshot"))
import grow  # noqa: E402

grow.CACHE = cache
import assemble as A  # noqa: E402

prefix.parent.mkdir(parents=True, exist_ok=True)
start = time.time()
A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=prefix)
record = dict(variant=variant, seed=seed, seconds=round(time.time() - start, 1), peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))
Path(f"{prefix}.build.json").write_text(json.dumps(record) + "\n")
print(record, flush=True)
