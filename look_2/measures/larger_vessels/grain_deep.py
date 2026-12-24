"""Deep pictures with a drawn-out grain in the outer noise zone: python grain_deep.py OUT NET.pkl ..."""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from both import *
import numpy as np
import grain_threads as gt
from vivarium_eye_vessels.octa import compose
from deep_search_h import numbers
from deep_fit import rms, targets
out = Path(sys.argv[1]); out.mkdir(exist_ok=True); _, dc = deep_numbers(); dc = dict(dc); dc["slabs.deep.top"] = ("ZEISS_IPL", -dc["slabs.deep.top"]) if not isinstance(dc["slabs.deep.top"], (list, tuple)) else dc["slabs.deep.top"]; dc["noise.1.top"] = dc["slabs.deep.top"]
plain_one = compose._correlated; mine = (dc["noise.1.corr_slow_px"], dc["noise.1.corr_fast_px"]); m, sd, groups = targets(); tot = {}
CASES = {"g0": None, "g1": (0.90, 0.50), "g2": (1.10, 0.45), "g3": (0.90, 0.40), "g4": (1.3, 0.5)}
for f in sys.argv[2:]:
    n = Path(f).stem; e = n.rsplit("_", 1)[1]; made = pickle.load(open(f, "rb"))
    for g, v in CASES.items():
        def correlated(normals, sigma, v=v):
            if v is None or not isinstance(sigma, tuple) or abs(sigma[0] - mine[0]) + abs(sigma[1] - mine[1]) > 1e-9: return plain_one(normals, sigma)
            return gt.ranked(gt.oriented(np.asarray(normals, float), *v))
        compose._correlated = correlated; pic = as_print(acquire.acquire(scene_of(made, camera_of(dc)), 7000 + int(e), Acquisition(), slabs=("deep",)).images["deep"]); p = out / f"{g}_{e}.png"; Image.fromarray(pic).save(p); v2 = numbers(pic, p); z = {q: rms((np.array(v2[q]) - m[q]) / sd[q]) for q in groups if q in v2}; tot.setdefault(g, []).append(z); print(g, e, f"mean {np.mean(list(z.values())):.2f}", " ".join(f"{q[:9]} {z[q]:.1f}" for q in z), flush=True)
