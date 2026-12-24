"""The groups that are measured after the runs, kept beside them: python measure_runs.py FOLDER WORKER WORKERS [--stay SECONDS]  -> FOLDER/NAME.more.json"""
import sys, json, os, time
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from outline import G, outline
from wander import wander
from voids import voids
from larger_of_runs import groups_of
from rooted import numbers as rooted
from rimline import rimline
from core import core
from course5 import course


def more_of(raw):
    w = wander(raw); r, l = rooted(raw), rimline(raw); return {"threads about": [float(v) for v in outline(raw)[4:12]], "wander": [float(v) for v in (*w["along_px"][:2], *w["across_px"][:3])], "voids": [float(v) for v in voids(raw)[:8]], **groups_of(raw), "rooted": [r[0], r[4], r[8], r[9], r[10]], "rim line": [l[0], l[1], l[2], l[4], l[5], l[7], l[10], l[11], l[12]], "core": core(raw), "course": (lambda c: [c[2], c[5], c[6], c[7], c[8], c[4]])(course(raw))}


if __name__ == "__main__":
    folder, worker, workers = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); stay = int(sys.argv[5]) if "--stay" in sys.argv else 0; quiet = 0
    while True:
        new = 0
        for i, p in enumerate(sorted(folder.glob("*.png"))):
            q = p.with_suffix(".more.json")
            if (hash(p.stem) if False else sum(map(ord, p.stem))) % workers != worker or q.exists() or not p.with_suffix(".json").exists(): continue
            try: q.write_text(json.dumps(more_of(G(p)))); new += 1
            except Exception as e: q.write_text(json.dumps({"failed": repr(e)}))
        quiet = 0 if new else quiet + 1
        if not stay or quiet * 20 > stay: break
        time.sleep(20)
