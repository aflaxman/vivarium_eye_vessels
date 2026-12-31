"""swirl.py NAME=PATTERN ... : do the lines about a gathering place turn away from it in one sense (a swirl), and how strong is their order? The eight clearest places of a deep picture (as stars.py finds them); in rings about them S = <exp 2i(line - radius)>: its real part (pointing), the size of its imaginary part, its length, each over the same about places at random in the field (noise); and the angle of S by rings against that of the first."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, "SCRATCH/tools_real")
import shape as Z
RINGS = [(40, 100), (100, 160), (160, 230), (230, 310), (310, 400), (400, 500)]; LEAVE = ("good062", "good074", "good077", "good053", "good068")


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; b = nd.zoom(a, 2, order=3, mode="nearest"); Z.LENGTH = 15.0
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0; inside = nd.distance_transform_edt(dark) * 5.0; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge
    sk, q = Z.lines_of(k, t, out); th = Z.direction(sk); G = Z.gathering(sk, th); G[~edge] = 0; G[dark & (inside > 60)] = 0; top = Z.peaks(G, 200)[:8]; rr, rc = np.nonzero(sk & (~dark | (inside < 60))); ang = th[rr, rc]; rng = np.random.default_rng(5); ok = np.argwhere(~dark & edge & (away > 100)); rand = ok[rng.integers(len(ok), size=60)]
    def of(places):
        res = np.full((len(places), len(RINGS)), np.nan, complex)
        for i, p in enumerate(places):
            dy, dx = rr - p[0], rc - p[1]; d = np.hypot(dy, dx) * 5.0; phi = np.arctan2(dy, dx)
            for j, (lo, hi) in enumerate(RINGS):
                m = (d >= lo) & (d < hi)
                if m.sum() > 12: res[i, j] = np.exp(2j * (ang[m] - phi[m])).mean()
        return res
    return of(top), of(rand)


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]:
            n, _, p = a.partition("="); R = pool.map(one, [f for f in sorted(glob.glob(p)) if not any(k in f for k in LEAVE)], chunksize=2); S, N = np.concatenate([r[0] for r in R]), np.concatenate([r[1] for r in R]); print(f"{n} ({len(R)} pictures, {len(S)} places); rings {RINGS}")
            show = lambda x: " ".join(f"{v:7.3f}" for v in x)
            print("  pointing (real part)     ", show(np.nanmean(S.real, 0)), " at random", show(np.nanmean(N.real, 0)))
            print("  rms of the imaginary part", show(np.sqrt(np.nanmean(S.imag ** 2, 0))), " at random", show(np.sqrt(np.nanmean(N.imag ** 2, 0))))
            print("  rms length               ", show(np.sqrt(np.nanmean(np.abs(S) ** 2, 0))), " at random", show(np.sqrt(np.nanmean(np.abs(N) ** 2, 0))))
            half = np.sqrt(np.nanmean(S.real ** 2, 0)); print("  rms real part            ", show(half), " at random", show(np.sqrt(np.nanmean(N.real ** 2, 0))))
            im = S.imag; print("  imaginary part, likeness of neighbouring rings", show([np.nanmean(im[:, j] * im[:, j + 1]) / np.sqrt(np.nanmean(im[:, j] ** 2) * np.nanmean(im[:, j + 1] ** 2)) for j in range(len(RINGS) - 1)]), " at random", show([np.nanmean(N.imag[:, j] * N.imag[:, j + 1]) / np.sqrt(np.nanmean(N.imag[:, j] ** 2) * np.nanmean(N.imag[:, j + 1] ** 2)) for j in range(len(RINGS) - 1)]), flush=True)
