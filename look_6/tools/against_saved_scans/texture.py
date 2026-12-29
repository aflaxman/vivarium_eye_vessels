"""texture.py OUT.json NAME=PATTERN ... [-- REAL_NAME [N]] : statistics of the texture of a saved scan outside the dark middle, after a blur of 1 px, from log-Gabor filters of five wavelengths (4, 6, 9, 13.5, 20 px of 10 um) and six directions; then a list of what is farthest from the real ones, in robust SD between real eyes.
 amp   mean amplitude of a wavelength over the mean grey;  cv  spread of the local amplitude over its mean;  p90/p99 its high percentiles over the mean;  along/across  likeness of the amplitude at a distance of so many wavelengths along or across the direction
 turn  likeness of the amplitudes at one place 30, 60, 90 degrees apart;  scale  likeness of the amplitudes of neighbouring wavelengths at a place;  line  mean cosine of the phase (1 bright line, -1 dark gap, 0 edge), weighted by amplitude;  cohere  mean coherence of the structure tensor
 grey  percentiles of the grey over its mean;  soft  spread of the local mean (window 8, 15, 30 px) over the mean;  softamp  the same of the local amplitude of all wavelengths"""
import glob, json, os, re, sys, warnings
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from multiprocessing import Pool
warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
eye = lambda f: int(re.findall(r"(\d{3})", os.path.basename(f))[0]); WAVES, N = (4, 6, 9, 13.5, 20), 6
u, v = np.meshgrid(np.fft.fftfreq(300), np.fft.fftfreq(300)); R = np.hypot(u, v); R[0, 0] = 1; T = np.arctan2(v, u); FILTERS = {}
for w in WAVES:
    g = np.exp(-np.log(R * w) ** 2 / (2 * np.log(.65) ** 2)); g[0, 0] = 0
    for o in range(N): d = np.angle(np.exp(1j * (T - o * np.pi / N))); FILTERS[w, o] = 2 * g * np.exp(-d ** 2 / (2 * (np.pi / N / 1.3) ** 2))
def corr(a, b, m): a, b = a[m], b[m]; a, b = a - a.mean(), b - b.mean(); return float((a * b).mean() / np.sqrt((a * a).mean() * (b * b).mean()))
def one(f):
    import shape
    raw = np.asarray(Image.open(f).convert("L"), float); up = nd.zoom(raw, shape.UP, order=1); mid = shape.middle_of(shape.ridges(up)[0])[::shape.UP, ::shape.UP]; a = nd.gaussian_filter(raw, 1.0)
    dist = nd.distance_transform_edt(~mid); use = dist > float(os.environ.get("FROM", "25")); use &= dist < float(os.environ.get("TO", "999")); use[:14] = use[-14:] = False; use[:, :14] = use[:, -14:] = False; m = a[use].mean(); a = a / m; F = np.fft.fft2(np.where(mid, a, a) - 1); o = {}; A = {}
    for (w, k), G in FILTERS.items(): A[w, k] = np.fft.ifft2(F * G)
    for w in WAVES:
        B = [np.abs(A[w, k]) for k in range(N)]; tot = np.mean(B, axis=0); o[f"amp_{w}"] = float(tot[use].mean()); o[f"cv_{w}"] = float(np.mean([b[use].std() / b[use].mean() for b in B])); o[f"p99_{w}"] = float(np.mean([np.percentile(b[use], 99) / b[use].mean() for b in B])); o[f"p10_{w}"] = float(np.mean([np.percentile(b[use], 10) / b[use].mean() for b in B]))
        o[f"cvall_{w}"] = float(tot[use].std() / tot[use].mean()); o[f"aniso_{w}"] = float(np.mean((np.max(B, axis=0) / tot)[use]))
        for d in () if os.environ.get("LIGHT") else (1, 2, 4):
            for name, turn in (("along", np.pi / 2), ("across", 0)):
                c = []
                for k in range(N):
                    t = k * np.pi / N + turn; s = (np.sin(t) * d * w / 1, np.cos(t) * d * w / 1); b = B[k]; q = nd.shift(b, s, order=1, mode="nearest"); ok = use & nd.shift(use.astype(float), s, order=0, mode="constant", cval=0).astype(bool); c.append(corr(b, q, ok))
                o[f"{name}_{w}_{d}"] = float(np.mean(c))
        for q in (1, 2, 3): o[f"turn_{w}_{30 * q}"] = float(np.mean([corr(B[k], B[(k + q) % N], use) for k in range(N)]))
        Z = [A[w, k] for k in range(N)]; o[f"line_{w}"] = float(np.mean([(z.real * np.abs(z))[use].sum() / (np.abs(z) ** 2)[use].sum() for z in Z])); o[f"strong_{w}"] = float(np.mean([np.mean((z.real / np.abs(z))[use & (np.abs(z) > np.percentile(np.abs(z)[use], 90))]) for z in Z]))
    for w, x in zip(WAVES[:-1], WAVES[1:]): o[f"scale_{w}"] = float(np.mean([corr(np.abs(A[w, k]), np.abs(A[x, k]), use) for k in range(N)]))
    for s in (1.5, 3, 6):
        gx, gy = nd.gaussian_filter(a, 1, (0, 1)), nd.gaussian_filter(a, 1, (1, 0)); xx, yy, xy = (nd.gaussian_filter(t, s) for t in (gx * gx, gy * gy, gx * gy)); c = np.sqrt((xx - yy) ** 2 + 4 * xy ** 2) / (xx + yy); o[f"cohere_{s}"] = float(c[use].mean())
    for p in (1, 5, 10, 25, 50, 75, 90, 95, 99): o[f"grey_{p}"] = float(np.percentile(a[use], p))
    E = np.sqrt(sum(np.abs(z) ** 2 for z in A.values()))
    for w in (8, 15, 30):
        k = nd.uniform_filter(use.astype(float), w); lo = nd.uniform_filter(np.where(use, a, 0), w) / k; hi = nd.uniform_filter(np.where(use, E, 0), w) / k; ok = use & (k > .7); o[f"soft_{w}"] = float(lo[ok].std()); o[f"softamp_{w}"] = float(hi[ok].std() / hi[ok].mean())
    return eye(f), o
if __name__ == "__main__":
    a = sys.argv[2:]; names = a[:a.index("--")] if "--" in a else a; res = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
    with Pool(int(os.environ.get("JOBS", "2")), initializer=os.setsid) as pool:
        for q in names:
            n, p = q.split("=", 1); done = res.setdefault(n, {}); F = [f for f in sorted(glob.glob(p)) if str(eye(f)) not in done and not (n == "real" and eye(f) == 62)]
            for e, o in pool.imap(one, F): done[str(e)] = o
            json.dump(res, open(sys.argv[1], "w")); print(n, len(done), flush=True)
