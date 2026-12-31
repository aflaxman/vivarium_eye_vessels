"""slow_ground.py NAME=DEEP_PATTERN ... : does the ground of the dark middle go along with the slow drift of the field round it? In every scan: eight sectors of 45 degrees; the ground 40 to 160 um inside the outline (mean grey, black share) and the field 80 to 700 um outside it (black share, contrast,
grey at 25 %). Printed: the spread between the sectors of one scan, and how the ground's deviation goes with the field's (slope in the units given and the likeness). First name = saved. /opt/vml."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
AGAIN = ("good062", "good074", "good077", "good053", "good068")


def one(f):
    d = np.asarray(Image.open(f).convert("L"), float); k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(d, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k)
    if m.sum() < 4000: return None
    q = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM; cy, cx = nd.center_of_mass(q > 0); yy, xx = np.indices(d.shape); a = np.degrees(np.arctan2(yy - cy, xx - cx)) % 360; rows = []
    for s in range(8):
        w = ((a - 45 * s) % 360) < 45; i = w & (q > 40) & (q < 160); o = w & (q < -80) & (q > -700)
        if i.sum() < 60 or o.sum() < 500: rows.append([np.nan] * 6); continue
        g, v = d[i], d[o]; rows.append([g.mean(), (g <= 2).mean(), v.mean(), (v <= 8).mean(), v.std() / v.mean(), np.percentile(v, 25)])
    r = np.array(rows); deep = r - np.nanmean(r, 0); return r, deep


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for x in sys.argv[1:]:
            n, p = x.split("=", 1); G = [g for g in pool.map(one, [f for f in sorted(glob.glob(p)) if not any(t in f for t in AGAIN)], chunksize=2) if g]; D = np.array([g[1] for g in G]); R = np.array([g[0] for g in G]); sd = np.nanstd(D, 1); c = lambda i, j: (lambda a, b: np.corrcoef(a, b)[0, 1])(*[v[np.isfinite(D[:, :, i]) & np.isfinite(D[:, :, j])] for v in (D[:, :, i], D[:, :, j])])
            sl = lambda i, j: (lambda a, b: (a * b).sum() / (b * b).sum())(*[v[np.isfinite(D[:, :, i]) & np.isfinite(D[:, :, j])] for v in (D[:, :, i], D[:, :, j])])
            opp = np.nanmean(D * np.roll(D, 4, 1), (0, 1)) / np.nanmean(D ** 2, (0, 1)); nxt = np.nanmean(D * np.roll(D, 1, 1), (0, 1)) / np.nanmean(D ** 2, (0, 1))
            print(f"{n:8s} {len(G)} scans | spread between sectors: ground mean {np.nanmean(sd[:, 0]):.2f} black {np.nanmean(sd[:, 1]):.3f}; field mean {np.nanmean(sd[:, 2]):.2f} black {np.nanmean(sd[:, 3]):.3f} contrast {np.nanmean(sd[:, 4]):.3f} grey at 25 % {np.nanmean(sd[:, 5]):.2f}")
            print(f"         likeness of ground black with field: mean {c(1, 2):+.2f} black {c(1, 3):+.2f} contrast {c(1, 4):+.2f} 25 % {c(1, 5):+.2f}; slope black on black {sl(1, 3):.2f}; ground mean with 25 % {c(0, 5):+.2f}, slope {sl(0, 5):.2f} | next sector: ground {nxt[1]:+.2f} field black {nxt[3]:+.2f} contrast {nxt[4]:+.2f}; opposite: {opp[1]:+.2f} {opp[3]:+.2f} {opp[4]:+.2f}")
