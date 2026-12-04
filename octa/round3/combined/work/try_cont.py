import sys, time, json
import numpy as np
OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
sys.path.insert(0, OCTA + "continuity/real/code")
import cont_measures as cm
import pictures as pc
rd = pc.rd
items = rd.scans("triton_3mm")
print(len(items), list(items[0].keys()), {k: str(v)[-40:] for k, v in items[0]["slabs"].items()})
it = items[3]
sup = rd.read_grey(it["slabs"]["superficial"])
t = time.time(); reg = pc.regions(sup, 9.375, "triton_3mm"); print("regions s", round(time.time() - t, 1), reg["zone_ok"], reg["zone_area_mm2"])
t = time.time(); res = cm.measure_bed(sup, 9.375, reg["ring"]); f = cm.flat(res); print("measure_bed s", round(time.time() - t, 1), len(f))
for k in sorted(f):
    if any(s in k for s in ("align", "closed", "link", "largest", "length")):
        print(k, f[k])
