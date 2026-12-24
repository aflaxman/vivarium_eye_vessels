"""The threads of deep pictures by the tools made for the superficial ones: holes, strands, streams, how far a thread can be followed; prints beside ours.  python deep_threads.py"""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from numbers10 import newer
from pathlib import Path
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
R = {n: C / "controls_deep" / f"{n}.png" for n in ("sacconi", "singer", "terheyden", "zheng")}; O = {f"e{e}": Path(f"/dev/shm/look2/deep_1/e{e}.png") for e in (102, 106, 108, 110, 114, 116, 120, 124, 130)}
a, b = [newer(str(p)) for p in R.values()], [newer(str(p)) for p in O.values()]
for g in a[0]:
    x, y = np.array([v[g] for v in a], float), np.array([v[g] for v in b], float)
    print(f"{g:10s} prints", np.round(np.nanmean(x, 0), 3), " sd", np.round(np.nanstd(x, 0, ddof=1), 3), "\n           ours  ", np.round(np.nanmean(y, 0), 3), " sd", np.round(np.nanstd(y, 0, ddof=1), 3))
