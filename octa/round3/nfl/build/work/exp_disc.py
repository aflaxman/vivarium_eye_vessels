"""Experiment 2: can the unchanged prototype build a 4.5 mm field about the centre of the disc?"""
import json, sys, time, traceback
from pathlib import Path
import assemble as A
from plan import eye_plan
seed = int(sys.argv[1])
W = Path(__file__).resolve().parent / "tmp"
W.mkdir(exist_ok=True)
plan = eye_plan(seed)
disc = plan["traits"]["disc"]
print("disc", disc, "radius", plan["traits"]["disc_radius"], flush=True)
t = time.time()
try:
    res = A.make(seed, (float(disc[0]), float(disc[1])), 4.5, 0.4, prefix=str(W / f"olddisc{seed}"))
    seg = res["segments"]
    print(json.dumps(dict(seconds=round(time.time() - t, 1), segments=len(seg), by_bed=seg.groupby("bed").size().to_dict(), peak_mb=res["meta"]["peak_memory_mb"],
                          wiring={k: v for k, v in res["meta"]["growth"]["wiring"].items() if k in ("tips", "tips_bare", "tips_tied", "tips_left_bare", "seconds", "their_length_mm")}), default=str))
except Exception:
    traceback.print_exc()
    print("FAILED after", round(time.time() - t, 1), "s")
