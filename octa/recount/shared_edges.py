"""Count, over many eyes, how many keep a plexus edge shared by an arterial and a venous vessel
when development has closed (state["shared_edges_left"]). Resumable: one line per seed."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from vivarium_eye_vessels.retina import plexus

out = Path(sys.argv[1])
first, last = int(sys.argv[2]), int(sys.argv[3])
done = set()
if out.exists():
    done = {json.loads(line)["seed"] for line in out.read_text().splitlines() if line.strip()}
with out.open("a") as handle:
    for seed in range(first, last + 1):
        if seed in done:
            continue
        start = time.time()
        state = plexus.run(seed)
        record = {
            "seed": seed,
            "shared_edges_left": int(state["shared_edges_left"]),
            "days": float(state["time_days"]),
            "seconds": round(time.time() - start, 1),
        }
        handle.write(json.dumps(record) + "\n")
        handle.flush()
