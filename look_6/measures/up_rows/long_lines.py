"""How much long straight threads stand out of the fine net: python long_lines.py KIND=PIC ...   (greatest answer over 24 ways of a filter 6 um wide and 15 to 110 um long, over the spread of the net)"""
import sys
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
from larger import *
LONG = (15, 30, 50, 75, 110)


def bar(angle, long, wide=6.0):
    n = int(3 * long / UM); yy, xx = np.mgrid[-n : n + 1, -n : n + 1] * UM; u, v = xx * np.cos(angle) + yy * np.sin(angle), -xx * np.sin(angle) + yy * np.cos(angle)
    e = np.exp(-0.5 * (u / long) ** 2) * (1 - (v / wide) ** 2) * np.exp(-0.5 * (v / wide) ** 2); return e / np.abs(e).sum()


def of_picture(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5
    dist = nd.distance_transform_edt(~s) * UM; far = nd.distance_transform_edt(~m) * UM; field = (dist > 60) & (far > 60); q = big.copy(); level, spread = big[field].mean(), big[field].std()
    q = np.where((dist > 25) & ~m, np.clip((big - level) / spread, -3, 3), 0.0); q = np.pad(q, 60, mode="reflect"); out = []
    for long in LONG:
        a = np.stack([fftconvolve(q, bar(t, long), mode="same")[60:-60, 60:-60] for t in ANGLES]); best = a.max(0)[field]; out += [float(best.mean()), float(np.percentile(best, 90)), float(np.percentile(best, 99))]
    return out


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(of_picture(G(f)))
    print("mean, 90 %, 99 % of the answer at", LONG, "um")
    for k, v in kinds.items(): v = np.array(v); print(f"  {k:6s}" + " | ".join(" ".join(f"{q:5.3f}" for q in v.mean(0)[i : i + 3]) for i in range(0, 15, 3)) + ("\n  sd    " + " | ".join(" ".join(f"{q:5.3f}" for q in v.std(0, ddof=1)[i : i + 3]) for i in range(0, 15, 3)) if k == "pr" else ""), flush=True)
