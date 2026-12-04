"""Synthetic trial of the strand generator: venular stems and arteriolar arms scattered in a box."""
import sys, time
import numpy as np
from PIL import Image, ImageDraw
import strands as S

out = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else "deep"
rng = np.random.default_rng(5)
box = (0.0, 0.0, 2.0, 2.0)
lat = S.Lattice(box)
gx, gy = lat.mesh()
price = np.ones(lat.shape, np.int64)
# a round zone without capillaries
price[np.hypot(gx - 1.0, gy - 1.0) < 0.22] = 0

def poly(p0, ang, length, bend, step=0.012):
    pts = [np.array(p0, float)]
    for k in range(int(length / step)):
        ang += bend * step
        pts.append(pts[-1] + step * np.array([np.cos(ang), np.sin(ang)]))
    return np.array(pts)

drains, dgroup, feeds, fgroup = [], [], [], []
skeleton = []
g = 0
if mode == "deep":
    # stems: 4 per mm2, each a venule with two to four curved stems
    centres = []
    while len(centres) < 16:
        c = rng.uniform(0.1, 1.9, 2)
        if all(np.hypot(*(c - q)) > 0.36 for q in centres) and np.hypot(*(c - 1.0)) > 0.35:
            centres.append(c)
    for c in centres:
        a0 = rng.uniform(0, 2 * np.pi)
        ns = rng.integers(2, 5)
        for s in range(ns):
            line = poly(c, a0 + 2 * np.pi * s / ns + rng.normal(0, 0.3), rng.uniform(0.10, 0.22), rng.normal(0, 4.0))
            skeleton.append((line, 2))
            for i, q in enumerate(line):
                drains.append(q); dgroup.append(g + i // 5)
            g += len(line) // 5 + 1
    # landings of arterioles: 10 per mm2, away from stems
    dr = np.array(drains)
    from scipy.spatial import cKDTree
    tr = cKDTree(dr)
    lands = []
    tries = 0
    while len(lands) < 40 and tries < 20000:
        tries += 1
        c = rng.uniform(0.05, 1.95, 2)
        if tr.query(c)[0] > 0.085 and all(np.hypot(*(c - q)) > 0.17 for q in lands) and np.hypot(*(c - 1.0)) > 0.3:
            lands.append(c)
    for c in lands:
        a0 = rng.uniform(0, 2 * np.pi)
        for s in range(2):
            line = poly(c, a0 + np.pi * s + rng.normal(0, 0.3), 0.06, rng.normal(0, 6.0))
            skeleton.append((line, 1))
            for i, q in enumerate(line):
                feeds.append(q); fgroup.append(g + i // 5)
            g += len(line) // 5 + 1
else:
    # superficial: alternating twigs pointing at the zone
    for s in range(14):
        ang = 2 * np.pi * s / 14 + rng.normal(0, 0.08)
        r0, r1 = rng.uniform(0.3, 0.45), 1.3
        start = np.array([1.0 + r1 * np.cos(ang), 1.0 + r1 * np.sin(ang)])
        line = poly(start, ang + np.pi + rng.normal(0, 0.1), r1 - r0, rng.normal(0, 1.0))
        skeleton.append((line, 1 + s % 2))
        for i, q in enumerate(line):
            (feeds if s % 2 == 0 else drains).append(q)
            (fgroup if s % 2 == 0 else dgroup).append(g + i // 5)
        g += len(line) // 5 + 1
feeds, drains = np.array(feeds), np.array(drains)
spacing = np.full(lat.shape, float(sys.argv[3]) if len(sys.argv) > 3 else 0.055)
t = time.time()
res = S.lay(S.seed_key(1), 7, lat, price, spacing, feeds, np.array(fgroup), drains, np.array(dgroup))
print("lay", round(time.time() - t, 2), "s; strands", len(res["strands"]), "dead", int(res["dead"].sum()), "joins", len(res["joins"]))
st = res["strands"]
scale = 600  # px per mm
im = Image.new("RGB", (int(2 * scale), int(2 * scale)), (0, 0, 0))
dr_ = ImageDraw.Draw(im)
def P(q):
    return (q[0] * scale, (2.0 - q[1]) * scale)
for k in range(len(st)):
    if res["dead"][k]:
        continue
    a, b = st.first[k] + res["lo"][k], st.first[k] + res["hi"][k]
    pts = st.xy[a : b + 1]
    dr_.line([P(q) for q in pts], fill=(240, 240, 240), width=3)
for a, b, side in res["joins"]:
    dr_.line([P(st.xy[a]), P(st.xy[b])], fill=(240, 240, 240), width=3)
for line, kind in skeleton:
    dr_.line([P(q) for q in line], fill=(255, 120, 60) if kind == 1 else (90, 170, 255), width=6)
im.save(out)
length = sum(np.hypot(*np.diff(st.xy[st.first[k] + res["lo"][k] : st.first[k] + res["hi"][k] + 1], axis=0).T).sum() for k in range(len(st)) if not res["dead"][k])
print("strand length per area", round(length / 4.0, 1), "mm/mm2")
