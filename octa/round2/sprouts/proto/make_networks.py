"""The networks of the design: eyes 6001 to 6008 as 3 mm fields at the fovea and eye 6001 as a 6 mm field,
in the exchange format of the round-1 prototype "units" (nodes and segments as parquet, the description as
JSON, the layer file as npz), and the comparison of the 3 mm field of eye 6001 with the same tissue in its
6 mm field. Resumable: a network that is there is not built again (--force builds all).

usage: python make_networks.py OUT_DIR [--force]
"""
import json
import os
import resource
import sys
import time

import assemble as A
import same_tissue as ST

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
force = "--force" in sys.argv
jobs = [(seed, 3.0, f"eye{seed}_3mm_fovea") for seed in range(6001, 6009)] + [(6001, 6.0, "eye6001_6mm_fovea")]
log = {}
for seed, side, name in jobs:
    prefix = os.path.join(out, name)
    if os.path.exists(prefix + ".json") and not force:
        continue
    t0 = time.time()
    res = A.make(seed, (0.0, 0.0), side, 0.4, prefix=prefix)
    log[name] = dict(seconds=round(time.time() - t0, 1), segments=len(res["segments"]), nodes=len(res["nodes"]),
                     peak_mb_of_the_process_so_far=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
    print(name, log[name], flush=True)
same = ST.compare(os.path.join(out, "eye6001_3mm_fovea"), os.path.join(out, "eye6001_6mm_fovea"))
with open(os.path.join(out, "same_tissue_eye6001_3mm_in_6mm.json"), "w") as f:
    json.dump(dict(what="every piece of the 3 mm field of eye 6001 (with its saved margin) looked up in the 6 mm field: both ends to 1 nm, radius, kind, bed, role", result=same, built=log), f, indent=1)
print(json.dumps({k: same[k] for k in ("pieces_compared", "without_partner", "other_radius", "other_kind", "large_field_pieces_there", "large_field_pieces_missing_in_small")}))
