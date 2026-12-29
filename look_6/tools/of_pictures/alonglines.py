"""Numbers that change slowly along the lines of a bed: what a strand is to the eye when it runs on past a junction. Everything is local: the number of a piece follows from what lies within ``reach`` of it along its line."""
import numpy as np


def links_of(x, y, a, b, strand, bed, least_deg=110.0, steps=3):
    """For every piece and each of its two ends (a, b) the piece that goes on there and by which of ITS ends it touches, -1 where a line ends. Within a strand the next piece goes on; where strands of one bed meet, two of them are one line if they run on into each other by an angle of at least ``least_deg`` between them, the straightest pair first, each end in one pair."""
    n = len(a); node = np.r_[a, b]; piece = np.r_[np.arange(n), np.arange(n)]; end = np.repeat([0, 1], n)
    other, touch = np.full((n, 2), -1), np.full((n, 2), -1)
    # within a strand: a node at which exactly two pieces of it end
    order = np.lexsort((end, piece, node, strand[piece])); s, q = strand[piece][order], node[order]
    new = np.r_[True, (s[1:] != s[:-1]) | (q[1:] != q[:-1])]; group = np.cumsum(new) - 1; size = np.bincount(group); first = np.flatnonzero(new)
    two = first[size == 2]; i, j = order[two], order[two + 1]
    other[piece[i], end[i]], touch[piece[i], end[i]] = piece[j], end[j]; other[piece[j], end[j]], touch[piece[j], end[j]] = piece[i], end[i]
    # the ends of strands, and in which direction each leaves its place
    p, e = np.nonzero(other < 0); at = np.where(e == 0, a[p], b[p]); here, out = p.copy(), 1 - e
    for _ in range(steps - 1):
        on = other[here, out] >= 0; nxt, side = other[here, out], touch[here, out]; here, out = np.where(on, nxt, here), np.where(on, 1 - side, out)
    far = np.where(out == 0, a[here], b[here]); dx, dy = x[far] - x[at], y[far] - y[at]; long = np.hypot(dx, dy); good = long > 0; dx, dy = np.divide(dx, long, where=good, out=0 * dx), np.divide(dy, long, where=good, out=0 * dy)
    # all pairs of ends at one place of one bed
    key = at.astype(np.int64) * 8 + bed[p]; order = np.argsort(key, kind="stable"); k = key[order]; pairs = []
    for step in range(1, 6):
        same = np.flatnonzero(k[step:] == k[:-step]); pairs.append(np.c_[order[same], order[same + step]])
    pairs = np.concatenate(pairs); cos = (dx[pairs[:, 0]] * dx[pairs[:, 1]] + dy[pairs[:, 0]] * dy[pairs[:, 1]]); keep = cos <= np.cos(np.radians(least_deg)); pairs, cos = pairs[keep], cos[keep]
    while len(pairs):  # the pair that is the straightest for both of its ends
        best = np.full(len(p), np.inf); np.minimum.at(best, pairs[:, 0], cos); np.minimum.at(best, pairs[:, 1], cos)
        won = (cos == best[pairs[:, 0]]) & (cos == best[pairs[:, 1]]); u, v = pairs[won].T; taken = np.zeros(len(p), bool)
        once = np.ones(len(u), bool)  # of two alike pairs with one end the first
        for w in range(len(u)):
            if taken[u[w]] or taken[v[w]]: once[w] = False
            taken[u[w]] = taken[v[w]] = True
        u, v = u[once], v[once]; other[p[u], e[u]], touch[p[u], e[u]] = p[v], e[v]; other[p[v], e[v]], touch[p[v], e[v]] = p[u], e[u]
        left = ~(taken[pairs[:, 0]] | taken[pairs[:, 1]]); pairs, cos = pairs[left], cos[left]
    return other, touch


def smooth_along(number, long, other, touch, reach):
    """Independent normal numbers of the pieces, each mixed with those within ``reach`` along its line by (1 - (d / reach)^2)^2, with unit variance."""
    n = len(number); total, square = number.astype(float).copy(), np.ones(n)
    for way in (0, 1):
        here, out, away, who = np.arange(n), np.full(n, way), np.zeros(n), np.arange(n)
        while len(who):
            nxt, side = other[here, out], touch[here, out]; on = nxt >= 0; who, nxt, side, away, here = who[on], nxt[on], side[on], away[on], here[on]
            away = away + 0.5 * (long[here] + long[nxt]); near = away < reach; who, here, out, away = who[near], nxt[near], 1 - side[near], away[near]
            w = (1 - (away / reach) ** 2) ** 2; total[who] += w * number[here]; square[who] += w**2
    return total / np.sqrt(square)
