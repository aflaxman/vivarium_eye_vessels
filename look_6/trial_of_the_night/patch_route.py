"""patch_route.py TREE : a trial in which the lines of the deep bed are not ridges of a noise alone but ways downhill on them to the nearest foot, which join each other as small rivers do."""
import sys
p = sys.argv[1] + "/src/vivarium_eye_vessels/retina/lines.py"
t = open(p).read()


def put(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)


put('''def _everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
''', '''ROUTE: dict | None = None  # the numbers of the trial, set by who runs it
_NOW: dict = {"bed": 0}


def _path_to_the_foot(banks: "Banks") -> np.ndarray:
    n = len(banks.x)
    jump = banks.parent.astype(np.int64).copy()
    has = jump >= 0
    far = np.zeros(n)
    far[has] = np.hypot(banks.x[has] - banks.x[jump[has]], banks.y[has] - banks.y[jump[has]])
    for _ in range(12):
        has = jump >= 0
        if not has.any():
            break
        add = far[jump[has]].copy()
        far[has] += add
        nxt = jump[jump[has]].copy()
        jump[has] = nxt
    return far


def _downhill(key, fine, banks, beyond, outside, rule):
    """The direction (dx, dy) of the flow in the cells of the fine lattice, towards the nearest
    foot by way of its crown, 0 where none is near."""
    r = ROUTE
    allb = banks if beyond is None else banks.and_those(beyond)
    vein = np.flatnonzero(allb.vtype == VEIN)
    sx, sy = allb.x[vein], allb.y[vein]
    off = r["road"] * _path_to_the_foot(allb)[vein]
    side = 4 * fine.side
    i0, j0 = int(np.floor(fine.i0 * fine.side / side)) - 1, int(np.floor(fine.j0 * fine.side / side)) - 1
    n, m = fine.shape[0] // 4 + 3, fine.shape[1] // 4 + 3
    x = side * (i0 + np.arange(n) + 0.5)
    y = side * (j0 + np.arange(m) + 0.5)
    X, Y = np.meshgrid(x, y, indexing="ij")
    P = np.column_stack([X.ravel(), Y.ravel()])
    k = min(r.get("nearest", 96), len(vein))
    d, at = cKDTree(np.column_stack([sx, sy])).query(P, k=k, distance_upper_bound=r["reach"])
    at_ = np.minimum(at, len(vein) - 1)
    cost = np.where(np.isfinite(d), d + off[at_], np.inf).min(axis=1)
    far = ~np.isfinite(cost)
    cost = np.where(far, r["reach"] + off.max(), cost).reshape(n, m)
    soft = ndimage.gaussian_filter(cost, r["soft"] / side)
    gx, gy = np.gradient(soft, side)
    dx, dy = -gx, -gy
    if outside is not None:
        out = outside(X, Y)
        ex, ey = np.gradient(ndimage.gaussian_filter(out, 0.04 / side), side)
        s = np.maximum(np.hypot(ex, ey), 1e-9)
        ex, ey = ex / s, ey / s
        s = np.maximum(np.hypot(dx, dy), 1e-9)
        dx, dy = dx / s, dy / s
        into = dx * ex + dy * ey
        near = np.exp(-((np.maximum(out, 0.0) / r["rim"]) ** 2))
        inward = np.exp(-((np.maximum(out, 0.0) / (2.0 * r["rim"])) ** 2))
        take = np.where(into < 0.0, np.maximum(near, inward), near) * into
        dx, dy = dx - take * ex, dy - take * ey
    s = np.hypot(dx, dy)
    dx, dy = np.where(s > 1e-6, dx / np.maximum(s, 1e-9), 0.0), np.where(s > 1e-6, dy / np.maximum(s, 1e-9), 0.0)
    if r.get("even", 0.0) > 0.0:
        dx, dy = (ndimage.gaussian_filter(v, r["even"] / side) for v in (dx, dy))
    ci = (fine.i0 + np.arange(fine.shape[0]) + 0.5) * fine.side / side - 0.5 - i0
    cj = (fine.j0 + np.arange(fine.shape[1]) + 0.5) * fine.side / side - 0.5 - j0
    grid = np.meshgrid(ci, cj, indexing="ij")
    fx, fy = (ndimage.map_coordinates(v, grid, order=1, mode="nearest") for v in (dx, dy))
    turn = math.radians(r["wander_deg"]) * _noise_over(key, "line_wander", tuple(r["wander_mm"]), fine)
    turn = turn + math.radians(r["wiggle_deg"]) * _noise_over(key, "line_wiggle", tuple(r["wiggle_mm"]), fine)
    s = np.hypot(fx, fy)
    ang = np.arctan2(fy, fx) + turn
    has = s > 0.05
    return np.where(has, np.cos(ang), 0.0), np.where(has, np.sin(ang), 0.0), (sx, sy)


def _routed(height, dx, dy, sinks, allowed, fine):
    """The cells through which enough ways downhill run: from every cell a way goes to the
    neighbour that is the highest of those ahead."""
    r = ROUTE
    n, m = fine.shape
    sx, sy = sinks
    x, y = fine.centres()
    sink = np.zeros(n * m, dtype=bool)
    si = np.floor(sx / fine.side).astype(int) - fine.i0
    sj = np.floor(sy / fine.side).astype(int) - fine.j0
    ok = (si >= 0) & (si < n) & (sj >= 0) & (sj < m)
    img = np.zeros((n, m), dtype=bool)
    img[si[ok], sj[ok]] = True
    img = ndimage.binary_dilation(img, iterations=2)
    best = np.full((n, m), -np.inf)
    to = np.full((n, m), -1, dtype=np.int64)
    number = np.arange(n * m).reshape(n, m)
    H = np.clip(height, -r["clip"], r["clip"])
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di == dj == 0:
                continue
            long = math.hypot(di, dj)
            ahead = (dx * di + dy * dj) / long
            one = (slice(max(-di, 0), n - max(di, 0)), slice(max(-dj, 0), m - max(dj, 0)))
            two = (slice(max(di, 0), n - max(-di, 0)), slice(max(dj, 0), m - max(-dj, 0)))
            score = np.full((n, m), -np.inf)
            fits = (ahead[one] >= r["ahead"]) & allowed[two]
            score[one] = np.where(fits, H[two] + r["straight"] * ahead[one], -np.inf)
            better = score > best
            best = np.where(better, score, best)
            goes = np.full((n, m), -1, dtype=np.int64)
            goes[one] = number[two]
            to = np.where(better, goes, to)
    to[img | ~allowed] = -1
    jump = to.ravel()
    gathers = allowed.ravel().astype(float)
    for _ in range(9):
        has = jump >= 0
        gathers = gathers + np.bincount(jump[has], weights=gathers[has], minlength=n * m)
        nxt = np.full(n * m, -1, dtype=np.int64)
        nxt[has] = jump[jump[has]]
        jump = nxt
    net = (gathers.reshape(n, m) >= r["begins_mm2"] / fine.side**2) & allowed
    net = ndimage.binary_closing(net, np.ones((3, 3), dtype=bool)) & allowed
    return skeletonize(net)


def _everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
''')
put('''    height = _heights(key, fine, angle, between, steer, rule)
    allowed = stands(*fine.centres())
''', '''    route = ROUTE is not None and _NOW["bed"] == 3
    if route:
        dx, dy, sinks = _downhill(key, fine, banks, _NOW["beyond"], outside, rule)
        there = np.hypot(dx, dy) > 0.5
        angle = np.where(there, np.arctan2(dy, dx), angle)
        steer = np.where(there, ROUTE["steer"], steer)
    height = _heights(key, fine, angle, between, steer, rule)
    allowed = stands(*fine.centres())
''')
put('''    line = skeletonize((height > rule.level) & allowed)
''', '''    line = skeletonize((height > rule.level) & allowed)
    if route:
        line = _routed(height, dx, dy, sinks, allowed, fine)
''')
put('''    bed_key = tissue.hash_u64(key, tissue.STREAMS["bed"], bed)
    with np.errstate(all="ignore"):
''', '''    bed_key = tissue.hash_u64(key, tissue.STREAMS["bed"], bed)
    _NOW["bed"], _NOW["beyond"] = int(bed), beyond
    with np.errstate(all="ignore"):
''')
open(p, "w").write(t)
