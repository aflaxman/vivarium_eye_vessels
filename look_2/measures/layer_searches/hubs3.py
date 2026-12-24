"""Small trees about the points at which the deep bed drains, each grown by itself: what a hub grows follows from its own numbers and from where the hubs about it lie, and from no tree of another hub. A trial.

A branch stops where another hub is nearer than its own (by ``clear``, so that two trees keep that distance without knowing each other), at the inner edge of the bed, and where it finds no way that keeps ``clear`` from what its tree has already.
trees(hubs, seed, outside, lumen, **numbers) -> x, y, parent (-1 for a hub), lumen (mm, diameter), way x, way y (towards the tip), hub"""
import numpy as np
STEP = 0.010
SWINGS = np.array([0.0, 0.26, -0.26, 0.52, -0.52])
NUMBERS = dict(arms=(6, 11), long=0.27, spread=0.35, longest=0.48, trunks=0.45, trunk_mm=(0.08, 0.24), trunk_long=1.0, clear=0.026, wander=8.0, pull=0.12, fork=(0.30, 0.70), fork_deg=(22.0, 42.0), second=0.6, thin=0.98, more=0.45, whole=0.5, power=0.6, trunk_lumen=1.75, unequal=0.0, fans=0.0, bend=0.0, free=0.035, shortest=0.045)


class _Hub:
    """The tree of one hub, on its way."""

    def __init__(self, rng, at, others, outside, n):
        self.rng, self.at, self.others, self.outside, self.n = rng, at, others, outside, n
        self.x, self.y, self.up = [at[0]], [at[1]], [-1]

    def branch(self, start, angle, length, free=None):
        """One branch of at most ``length`` from the node ``start``; its nodes, or none where it would be too short."""
        n, rng = self.n, self.rng; free = n["free"] if free is None else free; steps = int(round(length / STEP)); stray = np.radians(n["wander"]) * rng.normal(size=steps); curve = np.radians(n["bend"]) * rng.normal() / 30.0
        have = np.array([self.x, self.y]); x0, y0 = x, y = self.x[start], self.y[start]; turn, made = 0.0, []
        for k in range(steps):
            away = np.hypot(x - self.at[0], y - self.at[1]); off = (np.arctan2(y - self.at[1], x - self.at[0]) - angle + np.pi) % (2 * np.pi) - np.pi if away > 0.02 else 0.0
            turn = 0.75 * turn + stray[k]; angle += curve + 0.5 * turn + n["pull"] * off; u, v = x + STEP * np.cos(angle + SWINGS), y + STEP * np.sin(angle + SWINGS)
            room = np.hypot(u[:, None] - have[0], v[:, None] - have[1]).min(1); room[np.hypot(u - x0, v - y0) <= free] = np.inf; room[self.outside(u, v) < 0.01] = -1.0; good = np.flatnonzero(room >= n["clear"]); i = int(good[0]) if len(good) else int(np.argmax(room))
            if room[i] < 0.8 * n["clear"] or (len(self.others) and np.hypot(u[i] - self.others[:, 0], v[i] - self.others[:, 1]).min() < np.hypot(u[i] - self.at[0], v[i] - self.at[1]) + n["clear"]):
                break
            angle += SWINGS[i]; x, y = float(u[i]), float(v[i]); made.append((x, y))
        if len(made) * STEP < n["shortest"]:
            return []
        first = len(self.x); self.x += [p[0] for p in made]; self.y += [p[1] for p in made]; self.up += [start, *range(first, first + len(made) - 1)]; return list(range(first, first + len(made)))

    def way(self, i):
        return np.arctan2(self.y[i] - self.y[self.up[i]], self.x[i] - self.x[self.up[i]])

    def grown(self):
        n, rng = self.n, self.rng; size = lambda: n["long"] * reach * np.exp(n["spread"] * rng.normal()); side = lambda: 1.0 if rng.random() < 0.5 else -1.0
        strong = float(np.exp(n["unequal"] * rng.normal())); reach = min(1.4, strong**0.5); first = rng.uniform(0, 2 * np.pi); arms = max(3, int(round(rng.integers(n["arms"][0], n["arms"][1] + 1) * min(1.3, strong**0.5)))); has = rng.random() < n["trunks"]; fan = rng.random() < n["fans"]; wide = rng.uniform(2.4, 4.0) if fan else 2 * np.pi; plan, trunk = [], []
        if has:
            trunk = self.branch(0, first, min(n["longest"], rng.uniform(*n["trunk_mm"]) * n["trunk_long"] * min(1.5, strong)), free=0.0)
            for i in trunk[3:-1:4]:
                plan.append((0.8 * size(), i, self.way(i) + side() * np.radians(rng.uniform(40, 65))))
            for q in (-0.9, 0.0, 0.9) if trunk else ():
                plan.append((size(), trunk[-1], self.way(trunk[-1]) + q * rng.uniform(0.5, 1.0)))
        for j in range(1 if has else 0, arms):
            plan.append((size(), 0, first + (np.pi if has and fan else 0.0) + wide * ((j + 0.22 * rng.normal()) / arms - (0.5 if fan else 0.0))))
        forks = []
        for length, start, angle in sorted(plan, key=lambda p: -p[0]):
            forks.append((self.branch(start, angle, min(length, n["longest"])), 1))
        while forks:
            made, order = forks.pop(0)
            if len(made) < 9 or order > 3 or (order == 2 and rng.random() > n["second"]):
                continue
            k = int(len(made) * rng.uniform(*n["fork"])); i = made[k]; forks.append((self.branch(i, self.way(i) + side() * np.radians(rng.uniform(*n["fork_deg"])), (len(made) - k) * STEP * rng.uniform(0.8, 1.3)), order + 1))
            if order == 1:
                forks.append((made[k:], 2))
        up = np.array(self.up); beyond = np.zeros(len(up))
        for i in range(len(up) - 1, 0, -1):
            beyond[up[i]] += beyond[i] + STEP
        lumen = n["thin"] + n["more"] * min(1.6, strong) * np.minimum(1.0, beyond / n["whole"]) ** n["power"]; lumen[trunk] = np.maximum(lumen[trunk], 1.0 + (n["trunk_lumen"] - 1.0) * min(1.4, strong)); lumen[0] = n["thin"] + n["more"] * min(1.6, strong); return np.array(self.x), np.array(self.y), up, lumen


def trees(hubs, seed, outside, lumen, **numbers):
    n = {**NUMBERS, **numbers}; hubs = np.asarray(hubs, float); all_ = []
    for k, at in enumerate(hubs):
        d = np.hypot(*(hubs - at).T); all_.append(_Hub(np.random.default_rng([seed, 77, k]), at, hubs[(d > 0) & (d < 2 * n["longest"] + n["clear"])], outside, n).grown())
    m = len(hubs); x, y, p, s, h = [hubs[:, 0]], [hubs[:, 1]], [np.full(m, -1)], [np.array([q[3][0] for q in all_])], [np.arange(m)]; at = m
    for k, (u, v, up, size) in enumerate(all_):
        x.append(u[1:]); y.append(v[1:]); p.append(np.where(up[1:] == 0, k, up[1:] - 1 + at)); s.append(size[1:]); h.append(np.full(len(u) - 1, k)); at += len(u) - 1
    x, y, p, s, h = (np.concatenate(q) for q in (x, y, p, s, h)); up = np.maximum(p, 0); wx, wy = x - x[up], y - y[up]; r = np.maximum(np.hypot(wx, wy), 1e-9); return x, y, p, lumen * s, np.where(p >= 0, wx / r, 0.0), np.where(p >= 0, wy / r, 0.0), h


if __name__ == "__main__":
    import time
    from PIL import Image, ImageDraw
    from scipy.spatial import cKDTree
    from hubs import trees as older
    rng = np.random.default_rng(3); H = rng.uniform(-1.5, 1.5, (22, 2)); H = H[np.hypot(*H.T) > 0.6]; out = []
    for f in (older, trees):
        t = time.time(); x, y, p, s, *_, h = f(H, 3, lambda u, v: np.hypot(u, v) - 0.4, 0.0062, trunks=0.6, second=0.6, unequal=0.35, fans=0.3, bend=28.0); t = time.time() - t; L = Image.new("L", (900, 900), 0); D = ImageDraw.Draw(L)
        for i in np.flatnonzero(p >= 0):
            D.line([(300 * (x[i] + 1.5), 300 * (1.5 - y[i])), (300 * (x[p[i]] + 1.5), 300 * (1.5 - y[p[i]]))], fill=255, width=max(1, int(round(s[i] * 300 * 1.3))))
        out.append(np.asarray(L)); near = cKDTree(np.c_[x, y]).query(np.c_[x, y], k=12); other = np.where(h[near[1]] != h[:, None], near[0], 9).min(); print(len(H), "hubs", len(x), "nodes", round(len(x) * STEP / 8.5, 1), "mm per mm2;", round(t, 2), "s; nearest nodes of two trees", round(1000 * other, 1), "um")
    Image.fromarray(np.hstack([out[0], np.full((900, 8), 255, np.uint8), out[1]])).save("/dev/shm/look2/hubs3.png")
