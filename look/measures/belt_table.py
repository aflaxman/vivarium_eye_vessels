import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/probe")
import numpy as np
from one_run import numbers_of, BELT
from uneven import grey, reference, PICTURES
rows = {n: numbers_of(grey(str(p)), reference, b) for n, (p, b) in PICTURES.items() if n != "kawai"}
for g in sys.argv[1:]:
    n, path = g.split("=", 1); rows[n] = numbers_of(grey(path), reference)
print(f"{'':26s}" + "".join(f"{n[:9]:>10s}" for n in rows))
for part in ("belt", "belt out", "beside"):
    for k, name in enumerate(BELT):
        v = [rows[n][part][k] for n in rows]
        p = np.array(v[:4], float)
        print(f"{part:9s}{name:17s}" + "".join(f"{x:10.3f}" for x in v) + f"   {(np.nanmean(v[4:]) - p.mean()) / max(p.std(ddof=1), 1e-9):+6.1f}")
