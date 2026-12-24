import sys
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from deep_signs import G, as_shown
import greys2
greys2.AWAY = 75
print(f"{'grey':18s}" + "".join(f"{g:6d}" for g in (3, 6, 10, 15, 20, 30, 40, 60, 90, 130, 180, 220)) + "   share of the tissue's pixels: 0-2, below 10, 20, 40, 80, above 160")
for a in sys.argv[1:]:
    n, p = a.split("=", 1); raw = G(p); s = as_shown(raw); o = greys2.outside(raw.astype(np.uint8)); t = raw[o]
    print(f"{n:18s}" + "".join(f"{(np.median(s[raw == g]) if (raw == g).any() else np.nan):6.0f}" for g in (3, 6, 10, 15, 20, 30, 40, 60, 90, 130, 180, 220)) + "   " + " ".join(f"{v:.3f}" for v in ((t < 3).mean(), (t < 10).mean(), (t < 20).mean(), (t < 40).mean(), (t < 80).mean(), (t > 160).mean())))
