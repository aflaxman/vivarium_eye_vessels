"""Add the group "open net" (and "beads") to the runs of a folder whose pictures are kept, and to the targets.

    python add_open.py FOLDER [WORKER WORKERS]
"""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
from pathlib import Path
import numpy as np
from open_net import of
from uneven import grey, PICTURES
HERE = Path(__file__).resolve().parent
KEYS = ("closed_share 15", "ends_per_mm 15", "run_weighted 15", "closed_share 20", "ends_per_mm 20", "run_weighted 20",
        "hole 45 r2.5", "hole 60 r2.5", "hole 60 r3.5", "bright runs>8", "bright runs>14")


def open_group(raw, barred=None):
    v = of(raw, barred)
    # shares near 0 are read by their logarithm
    return [float(np.log(max(v[k], 0.004))) if k.startswith(("closed", "hole")) else float(v[k]) for k in KEYS]


def targets():
    d = json.loads((HERE / "targets3.json").read_text())
    if "open net" not in d["mean"]:
        v = np.array([open_group(grey(str(PICTURES[n][0])), PICTURES[n][1]) for n in ("sacconi", "singer", "terheyden", "zheng", "kawai")])
        d["mean"]["open net"] = v.mean(axis=0).tolist()
        least = np.array([0.45, 1.0, 5.0, 0.15, 0.7, 7.0, 0.30, 0.20, 0.35, 0.015, 0.015])
        d["sd"]["open net"] = np.maximum(v.std(axis=0, ddof=1), least).tolist()
        d["groups"].append("open net")
        (HERE / "targets3.json").write_text(json.dumps(d))
        print("prints", np.round(v, 2).tolist())
    return d


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    worker, workers = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1)
    targets()
    for p in sorted(folder.glob("*.json")):
        if int(p.stem) % workers != worker:
            continue
        d = json.loads(p.read_text())
        if "open net" in d["numbers"]:
            continue
        d["numbers"]["open net"] = open_group(grey(str(p.with_suffix(".png"))))
        p.write_text(json.dumps(d))
