"""Build the networks of the prototype, one per process so that time and peak memory are its own.

    python make_networks.py NAME      one of the names below
    python make_networks.py           all of them, each in a process of its own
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
FIELDS = {
    # name: (seed, centre or "disc", side in mm)
    "2001_fovea3mm": (2001, (0.0, 0.0), 3.0),
    "57_fovea3mm": (57, (0.0, 0.0), 3.0),
    "2001_fovea6mm": (2001, (0.0, 0.0), 6.0),
    "57_disc4p5mm": (57, "disc", 4.5),
    "2001_temporalsuperior3mm": (2001, (-4.24, 4.24), 3.0),
}


def one(name: str) -> None:
    import assemble as A
    from plan import eye_plan

    seed, centre, side = FIELDS[name]
    start = time.time()
    plan = eye_plan(seed)  # reads the grown eye from the cache (growing it takes 6 to 10 s more)
    loaded = time.time() - start
    if centre == "disc":
        centre = tuple(float(v) for v in plan["traits"]["disc"])
    res = A.make(seed, centre, side, MARGIN, prefix=OUT / name)
    total = time.time() - start
    seg = res["segments"]
    record = dict(name=name, seed=seed, centre=list(centre), side=side, margin=MARGIN, nodes=int(len(res["nodes"])), segments=int(len(seg)),
                  seconds_plan=round(loaded, 2), seconds_network=round(total - loaded, 2), seconds=res["meta"]["seconds"],
                  peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
                  units=len(res["out"]["units"]), unsolved_units=len(res["meta"]["unsolved_units"]))
    (OUT / f"{name}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        one(sys.argv[1])
    else:
        for name in FIELDS:
            subprocess.run([sys.executable, __file__, name], check=True)
