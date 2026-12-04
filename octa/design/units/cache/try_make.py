import time, sys
import numpy as np
import assemble as A, look
import interchange as ix
t = time.time()
res = A.make(2001, (0.0, 0.0), 3.0, 0.5)
print("seconds", time.time() - t, res["meta"]["seconds"], "nodes", len(res["nodes"]), "segments", len(res["segments"]), "MB", res["meta"]["peak_memory_mb"])
nodes, seg = res["nodes"], res["segments"]
print(ix.length_per_area(nodes, seg, (0, 0), 3.0).round(2).to_string(index=False))
sheet, _ = look.slabs(nodes, seg, (0, 0), 3.0, 304, scale=2)
sheet.save("cache/try_2001_3mm.png")
cap = seg[(seg.kind == 3)]
sp = cap.speed.to_numpy()
L = np.sqrt((nodes.x.to_numpy()[cap.a] - nodes.x.to_numpy()[cap.b])**2 + (nodes.y.to_numpy()[cap.a] - nodes.y.to_numpy()[cap.b])**2 + (nodes.depth.to_numpy()[cap.a] - nodes.depth.to_numpy()[cap.b])**2)
ok = np.isfinite(sp)
print("capillary speed mm/s: mean (length-weighted)", np.average(sp[ok], weights=L[ok]), "median", np.median(sp[ok]), "pct", np.percentile(sp[ok], [5, 25, 75, 95]), "nan share", 1 - ok.mean())
up = np.array([v for v in res["hydraulics"]["unit_pressure"].values() if v is not None and np.isfinite(v)])
print("pressure of feeding twig bases above venules mmHg", np.percentile(up, [5, 50, 95]), "unsolved", len(res["meta"]["unsolved_units"]))
for bed in range(5):
    m = (seg.kind == 3) & (seg.bed == bed) & np.isfinite(seg.speed)
    if m.any(): print("bed", bed, "mean speed", seg.speed[m].mean().round(3), "median", seg.speed[m].median().round(3))
