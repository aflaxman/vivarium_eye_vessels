"""Build the networks of the prototype, one per process so that time and peak memory are its own.

    python make_networks.py NAME      one of the names below
    python make_networks.py           all of them, one after the other (a network that is there is not made again)
    python make_networks.py again     all of them anew
"""
from __future__ import annotations

import json
import resource
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "networks"
MARGIN = 0.6
FIELDS = {f"{seed}_fovea3mm": (seed, (0.0, 0.0), 3.0) for seed in range(6001, 6009)}
FIELDS["6001_fovea6mm"] = (6001, (0.0, 0.0), 6.0)


def one(name: str) -> None:
    import assemble as A
    from plan import eye_plan

    seed, centre, side = FIELDS[name]
    start = time.time()
    eye_plan(seed)  # reads the grown eye from the cache (growing it takes 7 to 9 s more)
    loaded = time.time() - start
    res = A.make(seed, centre, side, MARGIN, prefix=OUT / name)
    total = time.time() - start
    record = dict(name=name, seed=seed, centre=list(centre), side=side, margin=MARGIN, nodes=int(len(res["nodes"])), segments=int(len(res["segments"])),
                  seconds_plan=round(loaded, 2), seconds_network=round(total - loaded, 2), seconds=res["meta"]["seconds"],
                  peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
                  units=len(res["out"]["units"]), deep_units=res["out"]["deep_units"], report=res["meta"]["report"])
    (OUT / f"{name}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] != "again":
        one(sys.argv[1])
    else:
        for name in FIELDS:
            if (OUT / f"{name}.build.json").exists() and len(sys.argv) == 1:
                continue  # "python make_networks.py again" makes every network anew
            subprocess.run([sys.executable, __file__, name], check=True)
