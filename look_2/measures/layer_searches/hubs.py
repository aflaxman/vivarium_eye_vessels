"""Small trees about the points at which the deep bed drains: from every hub some arms run out, fork, and end; some hubs have a short trunk. A trial.
trees(hubs, seed, outside, lumen, **numbers) -> x, y, parent (-1 for a hub), lumen (mm, diameter), way x, way y (towards the tip), hub"""
import numpy as np
from scipy.spatial import cKDTree
STEP = 0.010


def trees(hubs, seed, outside, lumen, arms=(6, 11), long=0.27, spread=0.35, longest=0.48, trunks=0.45, trunk_mm=(0.08, 0.24), clear=0.026, wander=8.0, pull=0.12, fork=(0.30, 0.70), fork_deg=(22.0, 42.0), second=0.6, thin=0.98, more=0.45, whole=0.5, power=0.6, trunk_lumen=1.75, unequal=0.0, least=0.0, fans=0.0, bend=0.0):
    rng = np.random.default_rng([seed, 77]); hubs = np.asarray(hubs, float); X, Y, P, H, B = [], [], [], [], []  # places, parent, hub, branch
    for k, (x, y) in enumerate(hubs):
        X.append(x); Y.append(y); P.append(-1); H.append(k); B.append(-1)
    near_hub = cKDTree(hubs); state = {"n": 0}

    strong = np.exp(unequal * rng.normal(size=len(hubs))) if unequal > 0 else np.ones(len(hubs)); strong[strong < least] = 0.0

    def grow(start, angle, length, free=0.035):
        """One branch from the node ``start``; returns its nodes."""
        b = state["n"]; state["n"] += 1; x, y, h = X[start], Y[start], H[start]; made = []; last = start; turn = 0.0; others = np.array([i for i in range(len(X))]); pts = np.c_[X, Y]; tree = cKDTree(pts) if len(pts) else None; x0, y0 = x, y; curve = np.radians(bend) * rng.normal() / 30.0 if bend > 0 else 0.0
        for _ in range(int(round(length / STEP))):
            radial = np.arctan2(y - hubs[h, 1], x - hubs[h, 0]); off = (radial - angle + np.pi) % (2 * np.pi) - np.pi if np.hypot(x - hubs[h, 0], y - hubs[h, 1]) > 0.02 else 0.0
            turn = 0.75 * turn + np.radians(wander) * rng.normal(); angle = angle + curve + 0.5 * turn + pull * off; best = None
            for swing in (0.0, 0.26, -0.26, 0.52, -0.52):
                u, v = x + STEP * np.cos(angle + swing), y + STEP * np.sin(angle + swing)
                if outside(np.array([u]), np.array([v]))[0] < 0.01:
                    continue
                far = np.hypot(u - x0, v - y0); d, i = tree.query([u, v], k=min(12, len(pts))); d, i = np.atleast_1d(d), np.atleast_1d(i)
                room = d[0] if far > free else np.inf
                if best is None or min(room, clear) > min(best[0], clear) + 1e-6:
                    best = (room, swing, u, v)
                if room >= clear:
                    break
            if best is None or best[0] < 0.8 * clear:
                break
            to_all, which = near_hub.query([best[2], best[3]], k=min(2, len(hubs))); own = np.hypot(best[2] - hubs[h, 0], best[3] - hubs[h, 1]); other = [q for q, w in zip(np.atleast_1d(to_all), np.atleast_1d(which)) if w != h]
            if other and other[0] < 1.05 * own:
                break
            angle += best[1]; x, y = best[2], best[3]; X.append(x); Y.append(y); P.append(last); H.append(h); B.append(b); last = len(X) - 1; made.append(last)
        if len(made) * STEP < 0.045:
            for _ in made:
                X.pop(); Y.pop(); P.pop(); H.pop(); B.pop()
            return []
        return made

    plan = []; trunk_nodes = {}
    for k in range(len(hubs)):
        first = rng.uniform(0, 2 * np.pi); n = int(rng.integers(arms[0], arms[1] + 1)); has = rng.random() < trunks; size = rng.uniform(*trunk_mm); s = strong[k]
        if s == 0.0:
            continue
        n = max(3, int(round(n * min(1.3, s ** 0.5)))); size *= min(1.5, s); reach = min(1.4, s ** 0.5); wide = rng.uniform(2.4, 4.0) if rng.random() < fans else 2 * np.pi
        if has:
            t = grow(k, first, size, free=0.0); trunk_nodes[k] = set(t)
            if t:  # arms along the trunk on both sides and about its end
                for i in range(3, len(t) - 1, 4):
                    a = np.arctan2(Y[t[i]] - Y[t[i - 1]], X[t[i]] - X[t[i - 1]]); plan.append((long * reach * np.exp(spread * rng.normal()) * 0.8, t[i], a + (1 if rng.random() < 0.5 else -1) * np.radians(rng.uniform(40, 65))))
                a = np.arctan2(Y[t[-1]] - Y[t[-2]], X[t[-1]] - X[t[-2]]) if len(t) > 1 else first
                for q in (-0.9, 0.0, 0.9):
                    plan.append((long * reach * np.exp(spread * rng.normal()), t[-1], a + q * rng.uniform(0.5, 1.0)))
        for j in range(n):
            if has and j == 0:
                continue
            plan.append((min(longest, long * reach * np.exp(spread * rng.normal())), k, first + (np.pi if has else 0.0) * (wide < 6) + wide * ((j + 0.22 * rng.normal()) / n - (0.5 if wide < 6 else 0.0))))
    forks = []
    for length, start, angle in sorted(plan, key=lambda v: -v[0]):
        made = grow(start, angle, min(length, longest))
        if len(made) >= 9:
            forks.append((made, 1))
    while forks:
        made, order = forks.pop(0)
        if order == 2 and rng.random() > second or order > 3:
            continue
        i = made[int(len(made) * rng.uniform(*fork))]; a = np.arctan2(Y[i] - Y[P[i]], X[i] - X[P[i]]); left = (len(made) - made.index(i)) * STEP
        new = grow(i, a + (1 if rng.random() < 0.5 else -1) * np.radians(rng.uniform(*fork_deg)), left * rng.uniform(0.8, 1.3))
        for part in (new, made[made.index(i) :] if order == 1 else []):
            if len(part) >= 9:
                forks.append((part, order + 1))
    x, y, parent, hub = np.array(X), np.array(Y), np.array(P), np.array(H); beyond = np.zeros(len(x))
    for i in range(len(x) - 1, len(hubs) - 1, -1):
        beyond[parent[i]] += beyond[i] + STEP
    size = lumen * (thin + more * np.minimum(1.6, strong[hub]) * np.minimum(1.0, beyond / whole) ** power)
    for nodes in trunk_nodes.values():
        for i in nodes:
            size[i] = max(size[i], lumen * (1.0 + (trunk_lumen - 1.0) * min(1.4, strong[hub[i]])))
    size[: len(hubs)] = lumen * np.where(strong > 0, thin + more * np.minimum(1.6, strong), 0.8); up = np.maximum(parent, 0); wx, wy = x - x[up], y - y[up]; n = np.maximum(np.hypot(wx, wy), 1e-9); return x, y, parent, size, np.where(parent >= 0, wx / n, 0.0), np.where(parent >= 0, wy / n, 0.0), hub


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(3); h = rng.uniform(-1.5, 1.5, (14, 2)); h = h[np.hypot(*h.T) > 0.6]; x, y, p, s, *_ = trees(h, 3, lambda u, v: np.hypot(u, v) - 0.4, 0.0062); L = Image.new("L", (900, 900), 0); D = ImageDraw.Draw(L)
    for i in np.flatnonzero(p >= 0):
        D.line([(300 * (x[i] + 1.5), 300 * (1.5 - y[i])), (300 * (x[p[i]] + 1.5), 300 * (1.5 - y[p[i]]))], fill=255, width=max(1, int(round(s[i] * 300 * 1.3))))
    L.save("/dev/shm/look2/hubs.png"); print(len(x), "nodes", round(len(x) * STEP / (9 - 0.5), 1), "mm per mm2")
