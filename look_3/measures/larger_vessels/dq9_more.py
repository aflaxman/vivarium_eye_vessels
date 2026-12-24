import json, sys
sys.path.insert(0, "/dev/shm/look2")
from pathlib import Path
import numpy as np
from deep_more import by_r, rim_run
from haze_get import get
from cs_fit2 import rings
n = 0
for p in sorted(Path("/dev/shm/look2/dq9").glob("*.json")):
    r = json.loads(p.read_text()); q = p.with_suffix(".png")
    if "rim run" in r["numbers"] or not q.exists(): continue
    d = get(str(q)); r["numbers"]["by r"] = [float(v) for v in by_r(d)]; r["numbers"]["rim run"] = rim_run(d); r["numbers"]["rings"] = rings(q, "deep").tolist(); p.write_text(json.dumps(r)); n += 1
print(n)
