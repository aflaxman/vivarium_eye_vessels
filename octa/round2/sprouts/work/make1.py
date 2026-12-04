"""Build one field and save it under work/nets; then draw its beds."""
import sys, time, json, resource
import numpy as np
import assemble as A
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import drawlib as D
seed = int(sys.argv[1]); side = float(sys.argv[2]); tag = sys.argv[3] if len(sys.argv) > 3 else "a"
cx = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
cy = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/"
t0 = time.time()
res = A.make(seed, (cx, cy), side, 0.4, prefix=W + f"nets/{seed}_{tag}")
print("seconds", round(time.time() - t0, 2), res["meta"]["seconds"], "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), "segments", len(res["segments"]))
for name, st in res["meta"]["growth"].items():
    print(name, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in st.items()})
nodes, seg = res["nodes"], res["segments"]
panels = [D.label(D.draw_bed(nodes, seg, b, (cx, cy), side, 1000, trees=t, colour=True), n) for b, t, n in (((1,), True, "superficial + trees"), ((2,), False, "intermediate"), ((3,), False, "deep"))]
D.row(panels).save(W + f"look/beds_{seed}_{tag}.png")
z = 1.0
panels = [D.label(D.draw_bed(nodes, seg, b, (cx, cy), z, 1000, trees=t, colour=True), n + " (1 mm)") for b, t, n in (((1,), True, "superficial + trees"), ((2,), False, "intermediate"), ((3,), False, "deep"))]
D.row(panels).save(W + f"look/zoom_{seed}_{tag}.png")
