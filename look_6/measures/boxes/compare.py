"""Two networks piece by piece. A piece is its two ends (x, y, depth rounded to 1e-9 mm), its
kind, its bed and its role, and its lumen; the pieces of either network that the other has not,
inside the square that both save, and by how much the lumens of the same pieces differ."""
import numpy as np

BEDS = {0: "nfl", 1: "sup", 2: "mid", 3: "deep", 4: "between", -1: "between"}


def pieces(net, square, edge=1e-6):
    """The pieces whose middle lies in a square: a table of whole numbers (two ends in nm, kind,
    bed, role), their radii, their middles, and how many middles lie within ``edge`` of the
    border of the square, which are left out."""
    nodes, seg = net[0], net[1]
    at = np.column_stack([nodes[c].to_numpy(float) for c in ("x", "y", "depth")])
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    middle = 0.5 * (at[a, :2] + at[b, :2])
    x0, x1, y0, y1 = square
    off = np.minimum.reduce(
        [middle[:, 0] - x0, x1 - middle[:, 0], middle[:, 1] - y0, y1 - middle[:, 1]]
    )
    inside, on_it = off > edge, np.abs(off) <= max(edge, 0.0)
    one, two = (np.rint(at[v[inside]] * 1e9).astype(np.int64) for v in (a, b))
    first = np.zeros(len(one), dtype=int)  # -1 where one comes first, 1 where two does
    for k in range(3):
        first = np.where(first == 0, np.sign(one[:, k] - two[:, k]), first)
    low = np.where((first <= 0)[:, None], one, two)
    high = np.where((first <= 0)[:, None], two, one)
    of = np.column_stack([seg[c].to_numpy(np.int64)[inside] for c in ("kind", "bed", "role")])
    return dict(
        key=np.column_stack([low, high, of]),
        radius=seg["radius"].to_numpy(float)[inside],
        middle=middle[inside],
        off=off[inside],
        on_the_border=int(on_it.sum()),
    )


def _as_bytes(key):
    key = np.ascontiguousarray(key)
    return key.view(np.dtype((np.void, key.dtype.itemsize * key.shape[1]))).ravel()


def compare(one, two):
    """What two tables of :func:`pieces` do not share."""
    p, q = _as_bytes(one["key"]), _as_bytes(two["key"])
    of_p, of_q = {}, {}
    for k, v in enumerate(p.tolist()):
        of_p.setdefault(v, []).append(k)
    for k, v in enumerate(q.tolist()):
        of_q.setdefault(v, []).append(k)
    alone_p = np.array(sorted(i for v, ks in of_p.items() if v not in of_q for i in ks), int)
    alone_q = np.array(sorted(i for v, ks in of_q.items() if v not in of_p for i in ks), int)
    twice = sum(len(k) > 1 for k in of_p.values()) + sum(len(k) > 1 for k in of_q.values())
    both = [(ks[0], of_q[v][0]) for v, ks in of_p.items() if v in of_q]
    i, j = np.array(both, int).reshape(-1, 2).T
    r, s = one["radius"][i], two["radius"][j]
    share = np.abs(r - s) / np.minimum(r, s)
    differs = np.flatnonzero(r != s)
    return dict(
        count=(len(p), len(q)),
        alone=(alone_p, alone_q),
        same=(i, j),
        share=share,
        differs=differs,
        twice=twice,
    )


def told(one, two, found):
    """The comparison in words and numbers."""
    alone_p, alone_q = found["alone"]
    lines = []
    off = np.r_[one["off"][alone_p], two["off"][alone_q]]
    middle = np.r_[one["middle"][alone_p], two["middle"][alone_q]]
    bed = np.r_[one["key"][alone_p, 7], two["key"][alone_q, 7]]
    lines.append(
        f"{found['count'][0]} and {found['count'][1]} pieces, {len(alone_p)} and "
        f"{len(alone_q)} alone, {one['on_the_border']} and {two['on_the_border']} on the "
        f"border, {found['twice']} written twice"
    )
    if len(off):
        k = int(np.argmax(off))
        lines.append(
            f"   the deepest {off[k]:.3f} mm inside, at ({middle[k, 0]:.3f}, "
            f"{middle[k, 1]:.3f}); by bed "
            + ", ".join(f"{BEDS.get(int(v), v)} {int(n)}" for v, n in zip(*np.unique(bed, return_counts=True)))
        )
    d = found["differs"]
    if len(d):
        share, i = found["share"][d], found["same"][0][d]
        k, m = int(np.argmax(share)), int(np.argmax(one["off"][i]))
        beds = one["key"][i, 7]
        lines.append(
            f"   {len(d)} pieces with two lumens: by {share.max():.3g} at the most, at "
            f"({one['middle'][i[k], 0]:.3f}, {one['middle'][i[k], 1]:.3f}), {one['off'][i[k]]:.3f} mm "
            f"inside; {int((share > 1e-9).sum())} by more than 1e-9, {int((share > 1e-3).sum())} by "
            f"more than 0.001, {int((share > 0.01).sum())} by more than 0.01; the deepest "
            f"{one['off'][i[m]]:.3f} mm inside; by bed "
            + ", ".join(f"{BEDS.get(int(v), v)} {int(n)}" for v, n in zip(*np.unique(beds, return_counts=True)))
        )
    return "\n".join(lines)


def numbers(one, two, found):
    """The comparison as numbers for a table."""
    alone, d = found["alone"], found["differs"]
    i = found["same"][0][d]
    off = np.r_[one["off"][alone[0]], two["off"][alone[1]], one["off"][i]]
    share = found["share"][d]
    return dict(
        pieces=list(map(int, found["count"])),
        alone=[len(v) for v in alone],
        lumens=len(d),
        over=[int((share > v).sum()) for v in (1e-9, 1e-3, 1e-2)],
        by=float(share.max()) if len(d) else 0.0,
        um=float(2000.0 * np.abs(one["radius"][i] - two["radius"][found["same"][1][d]]).max()) if len(d) else 0.0,
        deepest=float(off.max()) if len(off) else None,
    )
