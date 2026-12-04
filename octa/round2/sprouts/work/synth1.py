"""Synthetic test of the growth engine: a box with an axis field, a round zone and a straight barred strip."""
import sys, time
import numpy as np
from PIL import Image, ImageDraw
import hashing as H
import sprout as SP

OUT = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/look/"
key = H.seed_key(6001)
box = (-0.9, -0.9, 0.9, 0.9)
mode = sys.argv[1] if len(sys.argv) > 1 else "comb"
per_mm2 = float(sys.argv[2]) if len(sys.argv) > 2 else 200.0
params = {}
for item in sys.argv[3:]:
    k, v = item.split("=")
    params[k] = eval(v)
noise = H.Noise(key, H.STREAMS["axis"], (0.25, 0.6), components=2)

def axis(x, y):
    if mode == "comb":
        ang = 0.3 * noise(x, y, 0)
        return np.cos(ang), np.sin(ang), np.full(x.shape, 0.8)
    if mode == "vortex":  # towards the nearest of a few centres
        cx = np.array([-0.45, 0.4, 0.0, 0.55, -0.5]); cy = np.array([-0.4, -0.5, 0.45, 0.5, 0.35])
        d2 = (x[:, None] - cx[None, :]) ** 2 + (y[:, None] - cy[None, :]) ** 2
        k = np.argmin(d2, axis=1)
        vx, vy = cx[k] - x, cy[k] - y
        d = np.maximum(np.hypot(vx, vy), 1e-9)
        return vx / d, vy / d, np.clip(d / 0.05, 0, 1) * 0.9
    r = np.maximum(np.hypot(x, y), 1e-9)
    return x / r, y / r, np.full(x.shape, 0.8)

def barrier(x, y):
    depth = np.zeros(x.shape); ox = np.zeros(x.shape); oy = np.zeros(x.shape)
    if mode != "vortex":
        r = np.maximum(np.hypot(x, y), 1e-9)
        band = 0.03
        d1 = (0.25 + 0.6 * band - r) / band  # 1 at 12 um inside the outline
        depth, ox, oy = np.maximum(d1, 0), x / r, y / r
    if mode == "comb":  # a barred strip: |y - 0.5| < 0.04, margin 0.02
        d2 = (0.04 + 0.02 - np.abs(y - 0.5)) / 0.02
        s = np.where(y > 0.5, 1.0, -1.0)
        use = d2 > depth
        depth = np.where(use, d2, depth); ox = np.where(use, 0.0, ox); oy = np.where(use, s, oy)
    return depth, ox, oy

t0 = time.time()
seeds = SP.matern_seeds(key, H.STREAMS["seeds_svp"], box, 0.02, lambda x, y: np.full(x.shape, per_mm2), 0.45)
dep, _, _ = barrier(seeds["x"], seeds["y"])
ok = dep <= 0
sx, sy, si, sj = seeds["x"][ok], seeds["y"][ok], seeds["i"][ok], seeds["j"][ok]
n = len(sx)
ux, uy, coh = axis(sx, sy)
dev = np.deg2rad(28.0) * H.hash_normal(key, H.STREAMS["seeds_svp"], si, sj, 5)
hx, hy = SP._rotate(ux, uy, dev)
three = H.hash01(key, H.STREAMS["seeds_svp"], si, sj, 6) < 0.3
side = np.where(H.hash01(key, H.STREAMS["seeds_svp"], si, sj, 7) < 0.5, 1.0, -1.0)
tx, ty = SP._rotate(hx, hy, side * np.deg2rad(75.0 + 30.0 * H.hash01(key, H.STREAMS["seeds_svp"], si, sj, 8)))
node = np.r_[np.arange(n), np.arange(n), np.flatnonzero(three)]
arm_no = np.r_[np.zeros(n, int), np.ones(n, int), np.full(int(three.sum()), 2)]
shx = np.r_[hx, -hx, tx[three]]; shy = np.r_[hy, -hy, ty[three]]
skey = H.hash_u64(key, H.STREAMS["seeds_svp"], si[node], sj[node], 10 + arm_no)
start = (H.hash01(skey, H.STREAMS["branch"], 99) * 3.999).astype(int)
fixed = dict(x=sx, y=sy, capture=np.ones(n, bool), port=np.zeros(n, bool))
sd = dict(node=node, hx=shx, hy=shy, key=skey, start=start, cross=arm_no == 2, free=np.zeros(len(node), int), arm=np.zeros(len(node), int))
far_factor = params.pop("far", 1.3)
sites = SP.lattice_sites(key, H.STREAMS["wave2"], box, 0.02)
dep2, _, _ = barrier(sites["x"], sites["y"])
ok2 = dep2 <= 0
u2x, u2y, _ = axis(sites["x"][ok2], sites["y"][ok2])
dev2 = np.deg2rad(params.pop("dev2", 28.0)) * H.hash_normal(key, H.STREAMS["wave2"], sites["i"][ok2], sites["j"][ok2], 5)
h2x, h2y = SP._rotate(u2x, u2y, dev2)
L_target = params.pop("L", 25.0)
second = dict(x=sites["x"][ok2], y=sites["y"][ok2], far=np.full(int(ok2.sum()), far_factor / L_target), rank=sites["rank"][ok2],
              key=H.hash_u64(key, H.STREAMS["wave2"], sites["i"][ok2], sites["j"][ok2], 9), hx=h2x, hy=h2y)
if far_factor <= 0:
    second = None
t1 = time.time()
g = SP.grow(key, box, fixed, sd, axis, barrier, params, second)
print("second wave places", g["second_made"])
t2 = time.time()
ea, eb = SP.unique_edges(g["ea"], g["eb"])
x, y, ea, eb, origin, made = SP.resolve_crossings(g["x"], g["y"], ea, eb)
held = np.zeros(len(x), bool)
rank = H.u01(H.hash_u64(key, H.STREAMS["prune"], np.minimum(ea, eb), np.maximum(ea, eb)))
stay = SP.regress(x, y, ea, eb, held, np.zeros(len(ea), bool), rank)
t3 = time.time()
a, b = ea[stay], eb[stay]
length = np.hypot(x[a] - x[b], y[a] - y[b])
inner = (np.abs(x[a]) < 0.6) & (np.abs(y[a]) < 0.6)
left, right, area = SP.faces(x, y, a, b)
label, count, degree, end_a, end_b = SP.chains(len(x), a, b)
clen = np.bincount(label, length, minlength=count)
pos = area[area > 0] * 1e6
print(f"seeds {n} sprouts {g['sprouts']} nodes {len(x)} pieces {len(ea)} kept {int(stay.sum())} crossings made {made}")
print(f"ended: fused {(g['ended']==1).sum()} barred {(g['ended']==2).sum()} unfused {(g['ended']==3).sum()}")
print(f"length per area (inner 1.2 mm): {length[inner].sum() / 1.44:.1f} mm/mm2; meshes {len(pos)}: mean {pos.mean():.0f} median {np.median(pos):.0f} um2, cv {pos.std()/pos.mean():.2f}")
print(f"chain length mean {1e3*clen.mean():.0f} um; junctions deg3 {(degree==3).sum()} deg4+ {(degree>=4).sum()} deg1 {(degree==1).sum()}")
print(f"time: seeds {t1-t0:.2f} grow {t2-t1:.2f} graph {t3-t2:.2f} s")
scale = 1000  # px per mm
W = int(1.8 * scale)
im = Image.new("L", (W, W), 0)
d = ImageDraw.Draw(im)
for k in range(len(a)):
    d.line([((x[a[k]] + 0.9) * scale, (0.9 - y[a[k]]) * scale), ((x[b[k]] + 0.9) * scale, (0.9 - y[b[k]]) * scale)], fill=255, width=4)
im = im.resize((900, 900), Image.LANCZOS)
im.save(OUT + f"synth_{mode}.png")

# ---- slivers: meshes much longer than wide
per = np.bincount(np.r_[left, right], np.r_[length, length], minlength=len(area))
okf = area > 0
width = 2 * area[okf] / np.maximum(per[okf], 1e-12) * 1e3
print("meshes with hydraulic width < 6 um:", int((width < 6).sum()), " < 10 um:", int((width < 10).sum()), "of", int(okf.sum()))
thin = np.flatnonzero(okf)[width < 6]
for f in thin[:6]:
    k = np.flatnonzero((left == f) | (right == f))
    print("  mesh", f, "area um2", round(area[f] * 1e6), "perimeter um", round(per[f] * 1e3), "at", np.round(x[a[k]].mean(), 3), np.round(y[a[k]].mean(), 3), "owners", sorted(set(g["own"][np.minimum(a[k], len(g["own"]) - 1)].tolist()))[:6])
own_all = np.r_[g["own"], np.full(len(x) - len(g["own"]), -5)]
ord_all = np.r_[g["order"], np.full(len(x) - len(g["order"]), -5)]
for f in thin[:4]:
    k = np.flatnonzero((left == f) | (right == f))
    print("mesh", f)
    for kk in k:
        print("   piece", a[kk], b[kk], "deg", degree[a[kk]], degree[b[kk]], "own", own_all[a[kk]], own_all[b[kk]], "order", ord_all[a[kk]], ord_all[b[kk]], "len um", round(1e3 * length[kk], 1), "faces", left[kk], right[kk], "chain", label[kk], "ends", end_a[label[kk]], end_b[label[kk]])
