"""The 3 mm field at the fovea of one eye by the study's copy of the bed generator (octa/macula/engine/bed_proto,
only read) on the trees of a variant that code/grow.py kept (work/octa/eyes/VARIANT/eyeSEED.pkl).

    py.sh code_octa/build_field.py VARIANT SEED PREFIX

This file lies in a folder of its own so that no module of mine can stand in for one of the bed generator's
(it has a grow.py and a draw.py, as my code/ has).
"""
import json
import resource
import sys
import time
from pathlib import Path

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
variant, seed, prefix = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
cache = S / "octa/macula/bounded/verify_look/work/octa/eyes" / variant
assert (cache / f"eye{seed}.pkl").exists(), cache
proto = S / "octa/macula/engine/bed_proto"
sys.path.insert(0, str(proto))
import grow as bed_grow  # noqa: E402

assert str(proto) in bed_grow.__file__, bed_grow.__file__
bed_grow.CACHE = cache
import assemble as A  # noqa: E402

assert str(proto) in A.__file__, A.__file__
prefix.parent.mkdir(parents=True, exist_ok=True)
start = time.time()
A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=prefix)
record = dict(variant=variant, seed=seed, seconds=round(time.time() - start, 1), peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))
Path(f"{prefix}.build.json").write_text(json.dumps(record) + "\n")
print(record, flush=True)
