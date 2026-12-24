"""Trial: the drawn vessels turned about places in the tissue (eddies): each place z goes to p + (z - p) exp(i tau exp(-|z-p|^2 / 2 sigma^2)), which is one-to-one for any tau; the turn fades at the edge of the vessel-free middle."""
import numpy as np
from vivarium_eye_vessels.retina import wiring, tissue, side_trees
tissue.STREAMS.setdefault("eddy", 52057)  # a trial number

NUMBERS = {"sides": 0.0, "sides_at": 1.15, "sides_wide": 0.45, "others": 0.0, "other_wide": 0.42, "every": 0.9, "reach": 2.6, "fade": 0.35}
_turned = wiring.Meander.turned


def eddies_of(key, v):
    """Centres, turns and sizes: one on each side of the fovea, and one in every cell of a jittered lattice of ``every`` mm."""
    out = []; h = lambda *n: float(tissue.hash_normal(np.uint64(key), 52057, *n)); u = lambda *n: float(tissue.hash01(np.uint64(key), 52057, *n))
    if v["sides"]:
        for s in (0, 1):
            a = np.pi * s + 0.35 * np.clip(h(s, 1), -2, 2); r = v["sides_at"] * (1 + 0.12 * np.clip(h(s, 2), -2, 2)); t = v["sides"] * (1 + 0.25 * np.clip(h(s, 3), -2, 2)) * (1 if u(s, 4) < 0.5 else -1); out.append((r * np.cos(a), r * np.sin(a), t, v["sides_wide"] * np.exp(0.15 * np.clip(h(s, 5), -2, 2))))
    if v["others"]:
        n = int(np.ceil(v["reach"] / v["every"]))
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                m = (i + 50) * 1000 + j + 50; x, y = (i + u(m, 6) - 0.5) * v["every"], (j + u(m, 7) - 0.5) * v["every"]
                if np.hypot(x, y) < v["reach"]: out.append((x, y, v["others"] * np.clip(h(m, 8), -2, 2), v["other_wide"] * np.exp(0.2 * np.clip(h(m, 9), -2, 2))))
    return out


def turned(self, x, y):
    x, y = _turned(self, x, y)
    v = NUMBERS
    if not (v["sides"] or v["others"]): return x, y
    if not hasattr(self, "_eddies"): self._eddies = eddies_of(self._key, v)
    for px, py, tau, wide in self._eddies:
        dx, dy = x - px, y - py; d2 = dx * dx + dy * dy; near = np.flatnonzero(d2 < (4 * wide) ** 2)
        if not len(near): continue
        room, _ = self._room(x[near], y[near]); t = np.clip(room / v["fade"], 0, 1); a = tau * np.exp(-d2[near] / (2 * wide * wide)) * t * t * (3 - 2 * t); c, s = np.cos(a), np.sin(a); x[near], y[near] = px + c * dx[near] - s * dy[near], py + s * dx[near] + c * dy[near]
    return x, y


_init = wiring.Meander.__init__


def init(self, key, *a, **k):
    self._key = key; _init(self, key, *a, **k)


wiring.Meander.__init__, wiring.Meander.turned = init, turned


# --- trial: fewer kept vessels beside the fovea: the lumen from which a vessel is kept grows towards the horizontal through the fovea, by the factor 1 + beside cos^2 a within ``beside_mm``
KEEP = {"beside": 0.0, "beside_mm": (2.4, 3.4)}


def keep_factor(x, y):
    r = np.hypot(x, y); lo, hi = KEEP["beside_mm"]; t = np.clip((r - lo) / (hi - lo), 0, 1); share = 1 - t * t * (3 - 2 * t); return 1 + KEEP["beside"] * share * (x / np.maximum(r, 1e-9)) ** 2


wiring._TRIAL_KEEP = keep_factor
