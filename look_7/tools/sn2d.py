"""sn2d.py NAME=UP1|DEEP1|UP2|DEEP2;... ("saved" = the five pairs; NAME=@FOLDER = the pairs of a folder, env EYES): signal (what repeats) and noise (what changes) of two scans of an eye, laid on each other row by row (rows_align), by wavelength AND direction (along the row, slanted, across the rows), both layers. Values: power over the squared mean, saved first, then the ratio to saved."""
import glob, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
import rows_align as R
from repeats import load, prepared, registered, warped, middle
SIZE, EDGES = 48, np.array([.02, .06, .10, .14, .18, .22, .26, .30, .34, .38, .42, .46, .50])


def laid(job):
    import hashlib
    held = "/dev/shm/d/fit/laid/" + hashlib.md5(b"".join(open(f, "rb").read() for f in job)).hexdigest() + ".npz"
    if os.path.exists(held):
        z = np.load(held); return (*map(load, job), z["dy"].astype(float), z["dx"].astype(float), z["use"])
    got = _laid(job); os.makedirs(os.path.dirname(held), exist_ok=True); part = held[:-4] + f".{os.getpid()}.npz"
    np.savez(part, dy=np.broadcast_to(got[4], got[0].shape).astype(np.float32), dx=np.broadcast_to(got[5], got[0].shape).astype(np.float32), use=got[6]); os.replace(part, held); return got


def _laid(job):
    u1, d1, u2, d2 = map(load, job); dy, dx, inside, said = registered(u1, d1, u2, d2); A, B = [prepared(u1), prepared(d1)], [prepared(u2), prepared(d2)]; use = inside & ~middle(d1); s, top = R.shifts(A, B, dy, dx, use.astype(float), 1.0); L, Q, T = s; good = use.mean(1) > .5; g = good & (np.abs(L).max(1) < R.REACH - .1) & (np.abs(Q).max(1) < R.REACH - .1)
    c = [np.cov(L[g, q], Q[g, q]) for q in (0, 1)]; w = np.array([np.clip(c[q][0, 1] / max((c[q][0, 0] + c[q][1, 1] + 2 * c[q][0, 1]) / 4, 1e-6), 0, 1) for q in (0, 1)]); step = np.where(np.abs(T) < R.REACH - .1, T, 0) * w; return u1, d1, u2, d2, dy + step[:, :1], dx + step[:, 1:], use


def cross(a, b, use):
    n = a.shape[0]; w = np.outer(np.hanning(SIZE), np.hanning(SIZE)); pa = pb = 0.0; ab = 0j; k = 0; norm = (w ** 2).sum()
    for y in range(0, n - SIZE + 1, 12):
        for x in range(0, n - SIZE + 1, 12):
            if use[y:y + SIZE, x:x + SIZE].mean() < .97: continue
            p, q = a[y:y + SIZE, x:x + SIZE], b[y:y + SIZE, x:x + SIZE]; p, q = (p - p.mean()) / max(p.mean(), 1), (q - q.mean()) / max(q.mean(), 1); A, B = np.fft.fft2(p * w), np.fft.fft2(q * w); pa = pa + np.abs(A) ** 2; pb = pb + np.abs(B) ** 2; ab = ab + A * np.conj(B); k += 1
    return pa / k / norm, pb / k / norm, ab.real / k / norm


def one(job):
    u1, d1, u2, d2, dy, dx, use = laid(job); f = np.fft.fftfreq(SIZE); fx, fy = np.meshgrid(f, f); r = np.hypot(fx, fy); t = np.degrees(np.arctan2(np.abs(fy), np.abs(fx))); out = []
    for p, q in ((u1, u2), (d1, d2)):
        q0 = q; pa, _, ab = cross(p, warped(q, dy, dx, 5), use); _, pb, _ = cross(p, q0, use)  # the power of the second as it is, not as warped
        res = []
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            row = []
            for a, b in ((0, 90.1), (0, 25), (25, 65), (65, 90.1)): m = (r >= lo) & (r < hi) & (t >= a) & (t < b); P = (pa[m].mean() + pb[m].mean()) / 2; S = ab[m].mean(); row.append((P, S, P - S))
            res.append(row)
        out.append(res)
    return np.array(out)


def main():
    jobs = {}
    for k in sys.argv[1:]:
        if k == "saved": jobs[k] = [[R.S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]
        else:
            n, f = k.split("=", 1)
            if f[0] == "@": f = f[1:]; eyes = [e for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")}) if e in os.environ.get("EYES", e).split(",")]; jobs[n] = [[f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")] for e in eyes]
            else: jobs[n] = [p.split("|") for p in f.split(";") if p]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: np.array(pool.map(one, j, chunksize=1)) for n, j in jobs.items()}
    np.savez("/dev/shm/d/fit/sn2d.npz", **got); names = list(got); base = got[names[0]].mean(0); mid = (EDGES[1:] + EDGES[:-1]) / 2
    for l, layer in ((1, "deep"), (0, "upper")):
        for q, what in ((0, "power"), (1, "signal"), (2, "noise")):
            print(f"{layer} {what}; wavelength um".ljust(34), *[f"{10 / m:6.0f}" for m in mid])
            for d, way in enumerate(("all", "along rows", "slanted", "across rows")):
                print(f"  {names[0]:8s} {way:12s}".ljust(34), *[f"{v:6.2f}" for v in base[l, :, d, q]])
                for n in names[1:]: print(f"    {n:8s} over it".ljust(34), *[f"{v:6.2f}" for v in got[n].mean(0)[l, :, d, q] / base[l, :, d, q]])


if __name__ == "__main__": main()
