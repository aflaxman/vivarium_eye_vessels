import sys, json, subprocess
import numpy as np
import assemble as A
sys.path.insert(0, "measure")
import ringdir as RD
for w in (0.0, 0.25, 0.5):
    pre = f"work/n/scan_rim"
    A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix=pre, params={"axis_radial": {"svp": w}})
    r = RD.measure(RD.draw(pre))
    print("along weight", w, {k[5:]: round(v, 3) for k, v in r.items() if k.startswith("cos2")}, flush=True)
