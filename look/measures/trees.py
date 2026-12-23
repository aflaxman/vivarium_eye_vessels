"""The larger vessels of a picture as a graph: how often they branch, end, bend and run side by side.

    python trees.py [NAME=PICTURE ...]

The vessels of texture.py (brightest tenth of the picture smoothed over 20 um, pieces of 80 pixels
and more), thinned and pruned of spurs of 60 um and less.

  length      mm of line per mm2 of the picture without its dark middle
  forks       places where three lines meet, per mm of line
  ends        free ends inside the picture, per mm of line
  piece       median length between forks and ends (um)
  bent        median of (length of a piece over the straight way between its ends) for pieces of 150 um and more
  kinks       mean absolute turn between chords of 60 um, degrees per 100 um
  steep       median angle of the thinnest line at a fork to the line through the two others (degrees)
  beside      share of line that has another line that runs within 25 degrees of it 60 to 200 um away
  cv          spread of the width along the lines over its mean
"""

from __future__ import annotations

import sys
from pathlib import Path

import networkx as nx
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import at_the_greys, grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402


def graph_of(thin: np.ndarray) -> nx.Graph:
    g = nx.Graph()
    rows, cols = np.nonzero(thin)
    there = {(int(r), int(c)) for r, c in zip(rows, cols)}
    for r, c in there:
        g.add_node((r, c))
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            q = (r + dr, c + dc)
            if q in there:
                if dr and dc and ((r + dr, c) in there or (r, c + dc) in there):
                    continue
                g.add_edge((r, c), q, w=float(np.hypot(dr, dc)))
    return g


def pieces(g: nx.Graph) -> list[list]:
    knots = {n for n in g if g.degree(n) != 2}
    done, out = set(), []
    for n in knots:
        for m in g.neighbors(n):
            if frozenset((n, m)) in done:
                continue
            path, before, now = [n, m], n, m
            done.add(frozenset((n, m)))
            while now not in knots:
                following = [q for q in g.neighbors(now) if q != before]
                if not following:
                    break
                before, now = now, following[0]
                done.add(frozenset((before, now)))
                path.append(now)
            out.append(path)
    return out


def long(path: list) -> float:
    p = np.array(path, dtype=float)
    return float(np.hypot(*np.diff(p, axis=0).T).sum())


def measures(path: str, reference: np.ndarray, barred) -> dict[str, float]:
    picture = at_the_greys(grey(path), reference).astype(float) / 255.0
    broad = ndimage.gaussian_filter(picture, 2.0)
    vessel = broad > np.quantile(broad, 0.90)
    size = ndimage.label(vessel, structure=np.ones((3, 3)))[0]
    counts = np.bincount(size.ravel())
    vessel = vessel & (counts[size] >= 80)
    if barred is not None:
        x0, y0, x1, y1 = barred
        vessel[y0:y1, x0:x1] = False
    dark = ndimage.gaussian_filter(picture, 5.0) < 0.085
    label, many = ndimage.label(dark)
    zone = 0
    if many:
        area = np.bincount(label.ravel())
        area[0] = 0
        zone = area.max() if area.max() > 350 else 0
    g = graph_of(skeletonize(vessel))
    high, wide = picture.shape
    at_border = lambda n: n[0] < 4 or n[1] < 4 or n[0] >= high - 4 or n[1] >= wide - 4  # noqa: E731
    for _ in range(3):
        for p in pieces(g):
            ends = [n for n in (p[0], p[-1]) if g.degree(n) == 1 and not at_border(n)]
            if len(ends) == 1 and g.degree(p[0] if ends[0] == p[-1] else p[-1]) > 2 and long(p) <= 6.0:
                g.remove_nodes_from([n for n in p if g.degree(n) <= 2])
    parts = [p for p in pieces(g) if len(p) > 1]
    length = sum(long(p) for p in parts) * 0.01
    forks = [n for n in g if g.degree(n) >= 3]
    ends = [n for n in g if g.degree(n) == 1 and not at_border(n)]
    # forks nearer than 4 pixels to each other are one
    kept: list = []
    for n in forks:
        if all(np.hypot(n[0] - m[0], n[1] - m[1]) > 4 for m in kept):
            kept.append(n)
    depth = ndimage.distance_transform_edt(vessel)
    bent, turns, runs = [], [], 0.0
    lines, headings = [], []
    for p in parts:
        q = np.array(p, dtype=float)
        n = long(p)
        smooth = np.stack([ndimage.gaussian_filter1d(q[:, k], 1.5, mode="nearest") for k in (0, 1)], axis=1) if len(q) > 6 else q
        if n >= 15:
            bent.append(n / max(np.hypot(*(q[-1] - q[0])), 1e-6))
        if len(smooth) >= 13:
            chord = smooth[6:] - smooth[:-6]
            angle = np.arctan2(chord[:, 0], chord[:, 1])
            step = np.angle(np.exp(1j * (angle[6:] - angle[:-6]))) if len(angle) > 6 else np.array([])
            turns += list(np.abs(np.degrees(step)) / 0.6)
            runs += n
        if len(smooth) >= 7:
            tangent = np.gradient(smooth, axis=0)
            lines.append(smooth)
            headings.append(np.arctan2(tangent[:, 0], tangent[:, 1]))
    beside = 0.0
    if lines:
        xy = np.concatenate(lines)
        h = np.concatenate(headings)
        near = 0
        for k in range(len(xy)):
            d = np.hypot(*(xy - xy[k]).T)
            ring = (d >= 6) & (d < 20)
            if not ring.any():
                continue
            way = np.arctan2(xy[ring, 0] - xy[k, 0], xy[ring, 1] - xy[k, 1])
            across = np.abs(np.sin(way - h[k])) > 0.85
            same = np.abs(np.cos(h[ring] - h[k])) > np.cos(np.radians(25))
            near += bool((across & same).any())
        beside = near / len(xy)
    steep = []
    for n in kept:
        arms = []
        for m in list(g.neighbors(n)):
            walk, before, now = [n, m], n, m
            for _ in range(12):
                following = [q for q in g.neighbors(now) if q != before]
                if len(following) != 1:
                    break
                before, now = now, following[0]
                walk.append(now)
            if len(walk) >= 7:
                w = np.array(walk, dtype=float)
                arms.append((float(np.mean([depth[a] for a in walk[3:]])), np.arctan2(w[-1, 0] - w[0, 0], w[-1, 1] - w[0, 1])))
        if len(arms) == 3:
            arms.sort()
            through = np.arctan2(np.sin(arms[1][1]) - np.sin(arms[2][1]), np.cos(arms[1][1]) - np.cos(arms[2][1]))
            steep.append(np.degrees(np.arccos(min(1.0, abs(np.cos(arms[0][1] - through))))))
    widths = np.array([depth[n] for n in g])
    area = (high * wide - zone) * 1e-4
    return {
        "length": length / area,
        "forks": len(kept) / length,
        "ends": len(ends) / length,
        "piece": 10 * float(np.median([long(p) for p in parts])),
        "bent": float(np.median(bent)),
        "kinks": float(np.mean(turns)),
        "steep": float(np.median(steep)) if steep else float("nan"),
        "beside": beside,
        "cv": float(widths.std() / widths.mean()),
    }


def main() -> None:
    reference = grey(str(REAL / "terheyden.png"))
    table = {name: measures(str(path), reference, barred) for name, (path, barred) in PICTURES.items()}
    names = list(next(iter(table.values())))
    real = np.array([[table[p][n] for n in names] for p in PICTURES])
    mean, sd = np.nanmean(real, axis=0), np.nanstd(real, axis=0, ddof=1)
    print(f"{'':16s}" + "".join(f"{n[:9]:>10s}" for n in names))
    for p in PICTURES:
        print(f"{p:16s}" + "".join(f"{table[p][n]:10.3f}" for n in names))
    print(f"{'real mean':16s}" + "".join(f"{v:10.3f}" for v in mean))
    print(f"{'real spread':16s}" + "".join(f"{v:10.3f}" for v in sd))
    for given in sys.argv[1:]:
        name, path = given.split("=", 1)
        one = measures(path, reference, None)
        print(f"{name:16s}" + "".join(f"{one[n]:10.3f}" for n in names))
        print(f"{'':16s}" + "".join(f"{(one[n] - m) / max(s, 1e-9):+10.1f}" for n, m, s in zip(names, mean, sd)))


if __name__ == "__main__":
    main()
