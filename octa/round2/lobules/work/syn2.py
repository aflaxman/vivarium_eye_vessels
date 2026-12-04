"""Synthetic trial of the strand generator. python syn2.py OUT.png deep|sup [spacing_mm]"""
import sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
import strands as S

out = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else "deep"
gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.055
rng = np.random.default_rng(5)
SIDE = 2.0
box = (0.0, 0.0, SIDE, SIDE)
lat = S.Lattice(box)
gx, gy = lat.mesh()
price = np.ones(lat.shape, np.int64)
price[np.hypot(gx - 1.0, gy - 1.0) < 0.22 * (1 + 0.15 * np.cos(3 * np.arctan2(gy - 1.0, gx - 1.0)))] = 0

def poly(p0, ang, length, bend, step=0.012):
    pts = [np.array(p0, float)]
    for k in range(int(length / step)):
        ang += bend * step
        pts.append(pts[-1] + step * np.array([np.cos(ang), np.sin(ang)]))
    return np.array(pts)

drains, feeds, skeleton = [], [], []
if mode == "deep":
    centres = []
    while len(centres) < 16:
        c = rng.uniform(0.1, 1.9, 2)
        if all(np.hypot(*(c - q)) > 0.36 for q in centres) and np.hypot(*(c - 1.0)) > 0.38:
            centres.append(c)
    for c in centres:
        a0 = rng.uniform(0, 2 * np.pi)
        ns = rng.integers(2, 5)
        for s in range(ns):
            ang = a0 + 2 * np.pi * s / ns + rng.normal(0, 0.3)
            line = poly(c, ang, rng.uniform(0.10, 0.22), rng.normal(0, 4.0))
            skeleton.append((line, 2))
            drains += list(line)
            if rng.random() < 0.6:  # a side branch
                k = rng.integers(len(line) // 3, 2 * len(line) // 3 + 1)
                d = line[min(k + 1, len(line) - 1)] - line[k - 1]
                side = poly(line[k], np.arctan2(d[1], d[0]) + rng.choice([-1, 1]) * rng.uniform(0.7, 1.1), rng.uniform(0.06, 0.12), rng.normal(0, 5.0))
                skeleton.append((side, 2))
                drains += list(side[1:])
else:
    for s in range(14):
        ang = 2 * np.pi * s / 14 + rng.normal(0, 0.08)
        r0, r1 = rng.uniform(0.30, 0.50), rng.uniform(0.75, 1.1)
        start = np.array([1.0 + r1 * np.cos(ang), 1.0 + r1 * np.sin(ang)])
        line = poly(start, ang + np.pi + rng.normal(0, 0.12), r1 - r0, rng.normal(0, 1.0))
        skeleton.append((line, 1 + s % 2))
        (feeds if s % 2 == 0 else drains).extend(list(line))
drains = np.array(drains)
feeds = np.array(feeds) if feeds else None
spacing = np.full(lat.shape, gap)
t = time.time()
bed = S.Bed(S.seed_key(1), 7, lat, price, spacing).build(drains, None, feeds, None)
print("build", round(time.time() - t, 2), "s; strands", len(bed.first), "laid", int((bed.hi >= bed.lo).sum()), "by level", np.bincount(bed.level[bed.hi >= bed.lo]).tolist(),
      "ends", np.bincount(bed.end_kind[bed.hi >= bed.lo].ravel(), minlength=3).tolist(), "links", len(bed.links))
scale = 600
im = Image.new("RGB", (int(SIDE * scale), int(SIDE * scale)), (0, 0, 0))
dr = ImageDraw.Draw(im)
P = lambda q: (q[0] * scale, (SIDE - q[1]) * scale)
total = 0.0
struct = {1: feeds if feeds is not None else drains, }
for k in range(len(bed.first)):
    if bed.hi[k] < bed.lo[k]:
        continue
    a, b = bed.first[k] + bed.lo[k], bed.first[k] + bed.hi[k]
    pts = bed.xy[a : b + 1]
    total += np.hypot(*np.diff(pts, axis=0).T).sum()
    colour = (240, 240, 240) if bed.level[k] == 0 else (160, 255, 160)
    if len(pts) > 1:
        dr.line([P(q) for q in pts], fill=colour, width=3)
    for side, end in ((0, a), (1, b)):
        kind, at = bed.end_kind[k, side], bed.end_at[k, side]
        if kind == 2:
            dr.line([P(bed.xy[end]), P(bed.xy[at])], fill=(255, 230, 90), width=3)
            total += np.hypot(*(bed.xy[end] - bed.xy[at]))
        elif kind == 1:
            name = "feed" if (bed.mode == "between" and side == 0) else "drain"
            dr.line([P(bed.xy[end]), P(bed.struct_xy[name][at])], fill=colour, width=3)
        else:
            x, y = P(bed.xy[end])
            dr.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(255, 0, 0))
for a, b in bed.links:
    dr.line([P(bed.xy[a]), P(bed.xy[b])], fill=(255, 140, 220), width=3)
    total += np.hypot(*(bed.xy[a] - bed.xy[b]))
for line, kind in skeleton:
    dr.line([P(q) for q in line], fill=(255, 120, 60) if kind == 1 else (90, 170, 255), width=6)
im.save(out)
print("length per area", round(total / SIDE**2, 1), "mm/mm2 (strands, ties and cross-links; white level 0, green gap strands, yellow ties, pink cross-links, red rings blind ends)")
