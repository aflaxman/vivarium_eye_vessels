"""The networks of the prototype "combined": eyes 6001 to 6008 as 3 mm fields at the fovea and eye 6001 as a 6 mm
field, in the exchange format of round 2 (nodes and segments as parquet, the description as JSON, the layer file
as npz). Resumable: a network that is there is not built again (--force builds all). One process, one field at a
time. With --flow the tables carry flow, speed and pressure (assemble.solve; nothing of the geometry or of the
lumens depends on it).

usage: ../py.sh make_networks.py OUT_DIR [--force] [--flow] [--seeds 6001,6002]
"""
import json
import os
import resource
import sys
import time

import assemble as A

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
force = "--force" in sys.argv
flow = "--flow" in sys.argv
seeds = [int(s) for s in sys.argv[sys.argv.index("--seeds") + 1].split(",")] if "--seeds" in sys.argv else list(range(6001, 6009))
jobs = [(seed, 3.0, f"eye{seed}_3mm_fovea") for seed in seeds] + ([(6001, 6.0, "eye6001_6mm_fovea")] if 6001 in seeds else [])
record_path = os.path.join(out, "built.json")
log = json.load(open(record_path)) if os.path.exists(record_path) else {}
for seed, side, name in jobs:
    prefix = os.path.join(out, name)
    if os.path.exists(prefix + ".json") and not force:
        continue
    t0 = time.time()
    res = A.make(seed, (0.0, 0.0), side, 0.4, prefix=prefix, flow=flow)
    wiring = res["meta"]["growth"]["wiring"]
    log[name] = dict(seconds=round(time.time() - t0, 1), segments=len(res["segments"]), nodes=len(res["nodes"]),
                     peak_mb_of_the_process_so_far=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
                     halo_mm=res["meta"]["built"]["halo"], flow_solved=res["meta"]["built"]["flow_solved"],
                     taken_out_as_on_no_way_mm=round(wiring["their_length_mm"], 2), share_of_the_length_not_drawn=round(wiring["share_of_the_length_not_drawn"], 4),
                     what_is_saved_decided_otherwise_with_a_smaller_box=wiring.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"),
                     tips_left_bare=wiring["tips_left_bare"])
    print(name, json.dumps(log[name]), flush=True)
    with open(record_path, "w") as handle:
        json.dump(log, handle, indent=1)
